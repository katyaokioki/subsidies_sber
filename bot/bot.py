from aiogram import Bot, Dispatcher, types, executor
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

API_TOKEN = ''

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# Кнопки
keyboard = InlineKeyboardMarkup(row_width=1)
keyboard.add(
    InlineKeyboardButton("Отправить субсидию на почту", callback_data="send_subsidy"),
    InlineKeyboardButton("Подробнее про субсидию", callback_data="more_subsidy")
)

@dp.message_handler(commands=['start'])
async def send_welcome(message: types.Message):
    await message.answer(
        "Здравствуйте! Что вы хотите сделать?",
        reply_markup=keyboard
    )

@dp.callback_query_handler(lambda c: c.data == 'send_subsidy')
async def process_send_subsidy(callback_query: types.CallbackQuery):
    # Здесь добавь код для отправки на почту (например, через SMTP или API)
    await bot.answer_callback_query(callback_query.id, text="Субсидия отправлена на почту!")
    await bot.send_message(callback_query.from_user.id, "Ваша субсидия отправлена на указанную почту.")

@dp.callback_query_handler(lambda c: c.data == 'more_subsidy')
async def process_more_subsidy(callback_query: types.CallbackQuery):
    await bot.answer_callback_query(callback_query.id)
    await bot.send_message(callback_query.from_user.id,
        "Субсидия — это форма государственной поддержки, предоставляемая гражданам или организациям для покрытия части расходов..."
    )

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)
