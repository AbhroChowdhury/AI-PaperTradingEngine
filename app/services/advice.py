from typing import Protocol
from app.db.models import Trade
from app.api.routes import PortfolioOut
from openai import AsyncOpenAI
from app.core.config import settings
import json


class AdviceEngine(Protocol):
    async def get_advice(self, trade: Trade, portfolio: PortfolioOut) -> str:
        ...


class RuleBasedAdvice(AdviceEngine):
    async def get_advice(self, trade: Trade, portfolio: PortfolioOut) -> str:
        advice = []
        # Concentration check
        for position in portfolio.positions:
            if position.symbol == trade.symbol:
                position_value = position.qty * trade.price
                if portfolio.total_value > 0:
                    concentration = position_value / portfolio.total_value
                    if concentration > 0.3:
                        advice.append(
                            f"High concentration in {trade.symbol} ({concentration:.0%}). Consider diversifying."
                        )

        # Selling at a loss
        if trade.side == "SELL":
            for position in portfolio.positions:
                if position.symbol == trade.symbol and trade.price < position.avg_cost:
                    advice.append(
                        f"Selling {trade.symbol} at a loss. Reflect on your strategy."
                    )
        return " ".join(advice)


class LLMAdvice(AdviceEngine):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def get_advice(self, trade: Trade, portfolio: PortfolioOut) -> str:
        prompt = self._build_prompt(trade, portfolio)
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo",
                messages=[
                    {"role": "system", "content": "You are a financial advisor providing concise, helpful advice to a paper trader. Be insightful but remember this is a simulation. Keep responses to 2-3 sentences."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=150,
            )
            return response.choices[0].message.content or "No advice generated."
        except Exception as e:
            print(f"Error getting advice from OpenAI: {e}")
            return "Could not retrieve AI advice at this time."

    def _build_prompt(self, trade: Trade, portfolio: PortfolioOut) -> str:
        portfolio_dict = portfolio.dict()
        trade_dict = {
            "symbol": trade.symbol,
            "side": trade.side,
            "quantity": float(trade.quantity),
            "price": float(trade.price),
        }

        return f"""
        I just executed a trade and would like some advice.

        My current portfolio:
        {json.dumps(portfolio_dict, indent=2)}

        The trade I just made:
        {json.dumps(trade_dict, indent=2)}

        Based on this, what is your advice? For example, consider concentration risk, whether I'm realizing losses/gains, and overall portfolio health.
        """

async def get_portfolio_summary(portfolio: PortfolioOut) -> str:
    client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    prompt = f"""
    Please provide a brief, one-paragraph summary of the following investment portfolio.
    Analyze its diversification, cash position, and overall health.

    Portfolio:
    {json.dumps(portfolio.dict(), indent=2)}
    """
    try:
        response = await client.chat.completions.create(
            model="gpt-4-turbo",
            messages=[
                {"role": "system", "content": "You are a financial analyst summarizing a paper trading portfolio. Be concise and clear."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.5,
            max_tokens=200,
        )
        return response.choices[0].message.content or "Could not generate summary."
    except Exception as e:
        print(f"Error getting summary from OpenAI: {e}")
        return "Could not retrieve AI summary at this time."
