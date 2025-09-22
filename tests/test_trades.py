import pytest
import asyncio
from httpx import AsyncClient
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app
from app.db.session import AsyncSessionLocal
from app.db.models import User, Portfolio
import uuid
from decimal import Decimal


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def client():
    async with AsyncClient(app=app, base_url="http://test") as c:
        yield c


@pytest.fixture(scope="function", autouse=True)
async def db_session():
    async with AsyncSessionLocal() as session:
        yield session
        await session.rollback()  # Rollback transactions to keep db clean


@pytest.fixture(scope="function")
async def demo_user(db_session: AsyncSessionLocal):
    # Create a demo user for tests
    user_id = uuid.uuid4()
    user = User(id=user_id, handle="test_user")
    portfolio = Portfolio(user_id=user_id, cash=Decimal("200000.00"))
    db_session.add(user)
    db_session.add(portfolio)
    await db_session.commit()
    return user


async def test_trade_flow(client: AsyncClient, demo_user: User):
    # 1. Seed price
    response = await client.post(
        "/api/price/seed", json={"symbol": "MSFT", "price": "350.00"}
    )
    assert response.status_code == 200

    # 2. Place BUY order
    trade_payload = {
        "user_id": str(demo_user.id),
        "symbol": "MSFT",
        "side": "BUY",
        "qty": "20",
    }
    response = await client.post("/api/trades", json=trade_payload)
    assert response.status_code == 200
    assert response.json() == {"status": "trade executed"}

    # 3. Check portfolio
    response = await client.get(f"/api/portfolio?user_id={demo_user.id}")
    assert response.status_code == 200
    portfolio = response.json()
    assert Decimal(portfolio["cash"]) == Decimal("200000.00") - (
        Decimal("350.00") * 20
    )
    assert len(portfolio["positions"]) == 1
    assert portfolio["positions"][0]["symbol"] == "MSFT"
    assert Decimal(portfolio["positions"][0]["qty"]) == 20


async def test_concurrent_buys(client: AsyncClient, demo_user: User):
    # Seed price for a different symbol to avoid conflicts
    await client.post("/api/price/seed", json={"symbol": "GOOG", "price": "140.00"})

    # Demo user starts with 200,000. Each trade costs 140*10 = 1400.
    # 10 concurrent trades cost 14,000.
    trade_payload = {
        "user_id": str(demo_user.id),
        "symbol": "GOOG",
        "side": "BUY",
        "qty": "10",
    }

    async def place_trade():
        return await client.post("/api/trades", json=trade_payload)

    # Execute 10 trades concurrently
    results = await asyncio.gather(*[place_trade() for _ in range(10)])

    # Verify all trades were successful
    for res in results:
        assert res.status_code == 200

    # Final portfolio check
    response = await client.get(f"/api/portfolio?user_id={demo_user.id}")
    portfolio_state = response.json()

    # Initial cash 200,000 - 10 * (10 * 140) = 200,000 - 14,000 = 186,000
    # Let's check against a small tolerance for floating point arithmetic
    assert abs(Decimal(portfolio_state["cash"]) - Decimal("186000.00")) < Decimal(
        "0.01"
    )

    goog_position = next(
        (p for p in portfolio_state["positions"] if p["symbol"] == "GOOG"), None
    )
    assert goog_position is not None
    assert Decimal(goog_position["qty"]) == 100  # 10 trades * 10 qty
