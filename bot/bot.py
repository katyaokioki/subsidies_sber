import asyncio
import pandas as pd
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

from send_email import main_send_email
from func import good_subsidies_tg, subsidies_list
from paths import setup_paths, get_data_file_path

setup_paths()

API_TOKEN = '7585624163:AAEktpBHYvVGWL6iORmFthg6W0F76IXm7DY'

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

MAX_LENGTH = 4096

# Нижняя клавиатура с двумя кнопками
menu_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Получить субсидии")],
        [KeyboardButton(text="Запросить статистику")]
    ],
    resize_keyboard=True,
    one_time_keyboard=False
)

# Ваша inline-клавиатура для действий
def get_keyboard(shifr_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Отправить субсидию на почту", callback_data=f"send_subsidy:{shifr_id}")],
    ])

# Загрузка данных из файлов
excel_path = get_data_file_path('db.xlsx')
db = pd.read_excel(excel_path).head(5)




text_html = ""
# Предварительная генерация текста с субсидиями (можно обновлять динамически)
for value in db['Шифр отбора']:
    text_html_item = good_subsidies_tg(db, value)

welcome_text = (
    "Привет!\n\n"
    "Я помогу тебе найти подходящие субсидии.\n"
    "Используйте кнопки ниже, чтобы получить информацию."
)

async def send_long_message(message, text, **kwargs):
    for i in range(0, len(text), MAX_LENGTH):
        await message.answer(text[i:i+MAX_LENGTH], **kwargs)

@dp.message(Command("start"))
async def start_handler(message: types.Message):
    await message.answer(
        welcome_text,
        parse_mode="HTML",
        reply_markup=menu_keyboard
    )

@dp.message()
async def handle_menu_buttons(message: types.Message):
    if message.text == "Получить субсидии":
        df = db[db['prediction_code'] == 1]
        for value in df['Шифр отбора']:
            text_html_item = good_subsidies_tg(db, value)
            await message.answer(
                text_html_item,
                parse_mode="HTML",
                reply_markup=get_keyboard(value)  # передаем шифр отбора в кнопку
            )

    elif message.text == "Запросить статистику":
        # Формируем статистику и отправляем, при необходимости разбивая
        text = subsidies_list(db)
        await send_long_message(message, text, parse_mode="HTML")

@dp.callback_query()
async def callback_handler(callback: types.CallbackQuery):
    if callback.data.startswith("send_subsidy:"):
        # Извлекаем шифр отбора из callback_data
        shifr_id = callback.data.split(":")[1]
        recipients_list = ["viatkina.kati@yandex.ru", "kva020705@gmail.com"]
        main_send_email(db, shifr_id, recipients=recipients_list)
        # shifr_id = callback.data.split(":")[1]
        # main_send_email(db, shifr_id)
        await callback.answer("Субсидия отправлена на почту!")
        await callback.message.answer("Ваша субсидия отправлена на указанную почту.")
    elif callback.data == "statistics":
        text = subsidies_list(db)
        await callback.answer()
        await send_long_message(callback.message, text, parse_mode="HTML")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
