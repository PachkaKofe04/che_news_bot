from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)

from services import storage

router = Router()


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📨 Подписаться на новости")],
        ],
        resize_keyboard=True,
    )


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    text = (
        "Привет! 👋\n\n"
        "Это бот утреннего новостного дайджеста для Челябинска.\n\n"
        "Нажми «Подписаться на новости», чтобы каждый день в 07:30 получать свежие новости."
    )
    await message.answer(text, reply_markup=main_menu_keyboard())


@router.message(F.text == "📨 Подписаться на новости")
async def subscribe(message: Message) -> None:
    chat_id = message.chat.id
    storage.add_subscriber(chat_id)

    text = (
        "✅ Ты подписан на утреннюю рассылку новостей.\n\n"
        "Каждый день в 07:30 я буду присылать тебе свежие заголовки с ссылками.\n\n"
        "Чтобы отписаться и остановить бота, отправь команду /stop."
    )
    # убираем кнопку
    await message.answer(text, reply_markup=ReplyKeyboardRemove())


@router.message(Command("stop"))
async def cmd_stop(message: Message) -> None:
    chat_id = message.chat.id
    storage.remove_subscriber(chat_id)

    text = (
        "🚫 Подписка на новости отключена.\n\n"
        "Если захочешь вернуться — снова нажми «Подписаться на новости» через /start."
    )
    # возвращаем кнопку
    await message.answer(text, reply_markup=main_menu_keyboard())
