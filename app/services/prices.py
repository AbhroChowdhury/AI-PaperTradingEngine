import asyncio
from decimal import Decimal
import httpx
from app.core.config import settings

# In-memory cache for prices to avoid hitting the API too often
prices_cache: dict[str, Decimal] = {}
price_lock = asyncio.Lock()


async def get_price(symbol: str) -> Decimal | None:
    """
    Get the price of a stock. It first checks the in-memory cache,
    then falls back to the Finnhub API.
    """
    async with price_lock:
        if symbol in prices_cache:
            return prices_cache[symbol]

    try:
        async with httpx.AsyncClient() as client:
            url = f"https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={settings.FINNHUB_API_KEY}"
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            
            # Finnhub returns 'c' for current price
            if 'c' in data and data['c'] != 0:
                price = Decimal(str(data['c']))
                async with price_lock:
                    prices_cache[symbol] = price
                return price
            else:
                return None # No price data available
    except httpx.HTTPStatusError as e:
        print(f"Error fetching price for {symbol}: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

# The manual seeding function can be kept for testing or for assets not on Finnhub
async def set_price(symbol: str, price: Decimal) -> None:
    async with price_lock:
        prices_cache[symbol] = price
