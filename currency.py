import aiohttp

from config import API_URL


async def get_rates() -> dict:
    async with aiohttp.ClientSession() as session:
        async with session.get(API_URL, timeout=10) as response:
            data = await response.json()

    if data.get("result") != "success":
        raise ValueError("API xatolik qaytardi")

    return data["rates"]


def convert(amount: float, from_currency: str, to_currency: str, rates: dict) -> float:
    amount_in_usd = amount / rates[from_currency]
    return amount_in_usd * rates[to_currency]


def format_number(value: float) -> str:
    return f"{value:,.2f}".replace(",", " ")
