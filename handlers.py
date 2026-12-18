from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

from config import POPULAR_CURRENCIES, CURRENCY_NAMES
from currency import get_rates, convert, format_number

router = Router()


keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="100 USD UZS"), KeyboardButton(text="1 EUR UZS")],
        [KeyboardButton(text="/rates"), KeyboardButton(text="/help")],
    ],
    resize_keyboard=True,
)


@router.message(CommandStart())
async def start_handler(message: Message):
    text = (
        f"Assalomu alaykum, <b>{message.from_user.first_name}</b>! 👋\n\n"
        "Men valyuta konvertori botiman.\n"
        "Menga shunday yozing:\n\n"
        "<code>100 USD UZS</code>\n\n"
        "Ya'ni: <b>miqdor</b>, <b>qaysi valyutadan</b>, <b>qaysi valyutaga</b>."
    )
    await message.answer(text, reply_markup=keyboard)


@router.message(Command("help"))
async def help_handler(message: Message):
    text = (
        "<b>Qanday foydalanaman?</b>\n\n"
        "Xabar yuboring: <code>miqdor VALYUTA1 VALYUTA2</code>\n\n"
        "Misollar:\n"
        "<code>100 USD UZS</code> — 100 dollar necha so'm?\n"
        "<code>50 EUR USD</code> — 50 yevro necha dollar?\n"
        "<code>1 UZS USD</code> — 1 so'm necha dollar?\n\n"
    )
    await message.answer(text)


@router.message(Command("rates"))
async def rates_handler(message: Message):
    try:
        rates = await get_rates()
    except Exception:
        await message.answer("⚠️ Kurslarni olib bo'lmadi. Keyinroq urinib ko'ring.")
        return

    lines = ["<b>Bugungi kurslar</b> (1 birlik = ? so'm)\n"]
    for code in POPULAR_CURRENCIES:
        if code not in rates:
            continue
        name = CURRENCY_NAMES.get(code, code)
        lines.append(f"1 {code} ({name}) = {format_number(rates[code] * rates['UZS'])} UZS")

    await message.answer("\n".join(lines))


@router.message(F.text)
async def convert_handler(message: Message):
    text = message.text.strip()

    if text.startswith("/"):
        return

    text = text.upper().replace("->", " ").replace("→", " ").replace(" TO ", " ")
    parts = text.split()

    if len(parts) != 3:
        await message.answer(
            "Format: <code>100 USD UZS</code>\n"
            "Misol uchun: <code>25 EUR UZS</code>"
        )
        return

    amount_text, from_currency, to_currency = parts

    try:
        amount = float(amount_text.replace(",", "."))
    except ValueError:
        await message.answer("Miqdor raqam bo'lishi kerak. Masalan: <code>100 USD UZS</code>")
        return

    try:
        rates = await get_rates()
    except Exception:
        await message.answer("⚠️ Kurslarni olib bo'lmadi. Keyinroq urinib ko'ring.")
        return

    for code in (from_currency, to_currency):
        if code not in rates:
            await message.answer(
                f"Noma'lum valyuta: <b>{code}</b>\n"
                "Mavjud valyutalarni ko'rish uchun /rates ni bosing."
            )
            return

    result = convert(amount, from_currency, to_currency, rates)

    await message.answer(
        f"<b>{format_number(amount)} {from_currency}</b> = "
        f"<b>{format_number(result)} {to_currency}</b>\n\n"
        f"Kurs: 1 {from_currency} = "
        f"{format_number(rates[to_currency] / rates[from_currency])} {to_currency}"
    )
