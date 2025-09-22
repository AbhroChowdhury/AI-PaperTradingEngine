from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field, field_validator
from decimal import Decimal
from app.services import prices as price_service
from app.db.session import AsyncSession
from app.api import deps
import uuid
from sqlalchemy.future import select
from app.db.models import Portfolio, Position, Trade, User
from app.db.schemas import TradeOut
from sqlalchemy.orm import selectinload
from sqlalchemy import and_
import datetime
from app.services.advice import LLMAdvice, get_portfolio_summary


router = APIRouter()


class PriceSeed(BaseModel):
    symbol: str = Field(..., pattern=r"^[A-Z.]{1,8}$")
    price: Decimal = Field(..., gt=0)


class TradeData(BaseModel):
    user_id: uuid.UUID
    symbol: str = Field(..., pattern=r"^[A-Z.]{1,8}$")
    side: str
    qty: Decimal = Field(..., gt=0)
    price: Decimal | None = Field(None, gt=0)

    @field_validator("side")
    def side_must_be_buy_or_sell(cls, v):
        if v.upper() not in ["BUY", "SELL"]:
            raise ValueError("Side must be BUY or SELL")
        return v.upper()


class PositionOut(BaseModel):
    symbol: str
    qty: Decimal
    avg_cost: Decimal


class PortfolioOut(BaseModel):
    cash: Decimal
    positions: list[PositionOut]
    market_value: Decimal
    total_value: Decimal
    as_of: datetime.datetime


@router.get("/user/demo")
async def get_demo_user(db: AsyncSession = Depends(deps.get_db)):
    user_result = await db.execute(select(User).where(User.handle == 'demo'))
    user = user_result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Demo user not found")
    return user


@router.post("/price/seed")
async def seed_price(seed: PriceSeed):
    await price_service.set_price(seed.symbol, seed.price)
    return {"status": "ok"}


@router.get("/prices")
async def get_price(symbol: str):
    price = await price_service.get_price(symbol)
    if price is None:
        raise HTTPException(status_code=404, detail="Price not found")
    return {"symbol": symbol, "price": price}


@router.post("/trades")
async def execute_trade(
    trade: TradeData, db: AsyncSession = Depends(deps.get_db)
):
    async with db.begin():
        # Fetch portfolio with a lock
        portfolio_result = await db.execute(
            select(Portfolio)
            .where(Portfolio.user_id == trade.user_id)
            .with_for_update()
        )
        portfolio = portfolio_result.scalar_one_or_none()

        if not portfolio:
            raise HTTPException(status_code=404, detail="Portfolio not found")

        trade_price = trade.price
        if trade_price is None:
            trade_price = await price_service.get_price(trade.symbol)
            if trade_price is None:
                raise HTTPException(
                    status_code=404, detail=f"Price for {trade.symbol} not found"
                )

        trade_value = trade.qty * trade_price

        if trade.side.upper() == "BUY":
            if portfolio.cash < trade_value:
                raise HTTPException(status_code=400, detail="Insufficient funds")

            portfolio.cash -= trade_value

            # Upsert position
            position_result = await db.execute(
                select(Position).where(
                    and_(
                        Position.user_id == trade.user_id,
                        Position.symbol == trade.symbol,
                    )
                )
            )
            position = position_result.scalar_one_or_none()

            if position:
                new_qty = position.quantity + trade.qty
                new_avg_cost = (
                    position.quantity * position.average_cost + trade_value
                ) / new_qty
                position.quantity = new_qty
                position.average_cost = new_avg_cost
            else:
                position = Position(
                    user_id=trade.user_id,
                    symbol=trade.symbol,
                    quantity=trade.qty,
                    average_cost=trade_price,
                )
                db.add(position)

        elif trade.side.upper() == "SELL":
            position_result = await db.execute(
                select(Position).where(
                    and_(
                        Position.user_id == trade.user_id,
                        Position.symbol == trade.symbol,
                    )
                )
            )
            position = position_result.scalar_one_or_none()

            if not position or position.quantity < trade.qty:
                raise HTTPException(
                    status_code=400, detail="Insufficient position quantity"
                )

            portfolio.cash += trade_value
            position.quantity -= trade.qty
            if position.quantity == 0:
                await db.delete(position)

        # Record the trade
        new_trade = Trade(
            user_id=trade.user_id,
            symbol=trade.symbol,
            side=trade.side.upper(),
            quantity=trade.qty,
            price=trade_price,
        )
        db.add(new_trade)
        await db.flush()
        await db.refresh(new_trade)

    return new_trade


@router.get("/portfolio")
async def get_portfolio(
    user_id: uuid.UUID, db: AsyncSession = Depends(deps.get_db)
):
    portfolio_result = await db.execute(
        select(Portfolio).where(Portfolio.user_id == user_id)
    )
    portfolio = portfolio_result.scalar_one_or_none()

    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    positions_result = await db.execute(
        select(Position).where(Position.user_id == user_id)
    )
    positions = positions_result.scalars().all()

    market_value = Decimal(0)
    positions_out = []
    for pos in positions:
        current_price = await price_service.get_price(pos.symbol) or pos.average_cost
        market_value += pos.quantity * current_price
        positions_out.append(
            PositionOut(
                symbol=pos.symbol, qty=pos.quantity, avg_cost=pos.average_cost
            )
        )

    total_value = portfolio.cash + market_value

    return PortfolioOut(
        cash=portfolio.cash,
        positions=positions_out,
        market_value=market_value,
        total_value=total_value,
        as_of=datetime.datetime.utcnow(),
    )


@router.get("/portfolio/summary")
async def get_summary(user_id: uuid.UUID, db: AsyncSession = Depends(deps.get_db)):
    portfolio = await get_portfolio(user_id, db)
    summary = await get_portfolio_summary(portfolio)
    return {"summary": summary}


@router.get("/advice")
async def get_advice(last_trade_id: uuid.UUID, db: AsyncSession = Depends(deps.get_db)):
    trade_result = await db.execute(select(Trade).where(Trade.id == last_trade_id))
    trade = trade_result.scalar_one_or_none()

    if not trade:
        raise HTTPException(status_code=404, detail="Trade not found")

    portfolio = await get_portfolio(trade.user_id, db)

    advice_engine = LLMAdvice()
    advice = await advice_engine.get_advice(trade, portfolio)
    return {"advice": advice}
