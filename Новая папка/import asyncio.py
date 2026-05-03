import asyncio
from aiogram import Bot, Dispatcher, types
from sqlalchemy.ext.asyncio import AsyncSession
from database import SessionLocal
import crud
from config import BOT_TOKEN
import phonenumbers

bot = Bot(token=8009782354:AAHQ0YckUogaANeaeItVU-l32YS3GunsNas)
dp = Dispatcher()

def normalize(number: str):
    try:
        parsed = phonenumbers.parse(number, "KZ")
        return phonenumbers.format_number(
            parsed, phonenumbers.PhoneNumberFormat.E164
        )
    except:
        return None

@dp.message()
async def handle(message: types.Message):
    raw_number = message.text
    number = normalize(raw_number)

    if not number:
        await message.answer("❌ Неверный номер")
        return

    async with SessionLocal() as db:
        phone = await crud.get_phone(db, number)

        if not phone:
            await message.answer(f"📞 {number}\n❓ Нет данных")
        else:
            await message.answer(
                f"📞 {number}\n"
                f"👤 {phone.name or 'Неизвестно'}\n"
                f"⚠️ Спам: {int(phone.spam_score*100)}%"
            )

async def start_bot():
    await dp.start_polling(bot)