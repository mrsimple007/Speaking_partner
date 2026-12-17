"""
The bot's command menu (the "/" list in Telegram), in English, Uzbek
and Russian. Registered at startup with setMyCommands:

- English is the default list, shown to everyone whose Telegram app
  language isn't Uzbek or Russian.
- Uzbek / Russian lists are shown to users whose Telegram app language
  is uz / ru (Telegram picks the list by the app language, not by the
  bot's UI-language setting).

Admin-only commands (/admin, /send) are deliberately not listed, and
/share is omitted because it duplicates /invite.
"""
import logging
from typing import Dict, List, Optional, Tuple

from telegram import BotCommand

logger = logging.getLogger(__name__)

COMMAND_ORDER = ["start", "menu", "stop", "stats", "profile", "premium", "invite", "leaderboard"]

DESCRIPTIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "start": "Start the bot / sign up",
        "menu": "Main menu",
        "stop": "End the current chat or AI practice",
        "stats": "My weekly practice stats",
        "profile": "My profile",
        "premium": "Premium plans",
        "invite": "Invite friends",
        "leaderboard": "Top inviters",
    },
    "uz": {
        "start": "Botni ishga tushirish / ro'yxatdan o'tish",
        "menu": "Asosiy menyu",
        "stop": "Joriy suhbat yoki AI mashqni tugatish",
        "stats": "Haftalik mashq statistikam",
        "profile": "Mening profilim",
        "premium": "Premium tariflar",
        "invite": "Do'stlarni taklif qilish",
        "leaderboard": "Eng faol taklif qiluvchilar",
    },
    "ru": {
        "start": "Запустить бота / регистрация",
        "menu": "Главное меню",
        "stop": "Завершить чат или практику с ИИ",
        "stats": "Моя статистика за неделю",
        "profile": "Мой профиль",
        "premium": "Тарифы Premium",
        "invite": "Пригласить друзей",
        "leaderboard": "Лучшие приглашающие",
    },
}

# (language_code passed to Telegram, description set). None = default list.
REGISTRATIONS: List[Tuple[Optional[str], str]] = [(None, "en"), ("uz", "uz"), ("ru", "ru")]


def build_commands(lang: str) -> List[BotCommand]:
    texts = DESCRIPTIONS[lang]
    return [BotCommand(cmd, texts[cmd]) for cmd in COMMAND_ORDER]


async def register_commands(bot) -> int:
    """Sets the default, Uzbek and Russian command lists. Never raises:
    a failure here must not stop the bot from starting. Returns how many
    lists were registered."""
    done = 0
    for language_code, lang in REGISTRATIONS:
        try:
            await bot.set_my_commands(build_commands(lang), language_code=language_code)
            done += 1
        except Exception:
            logger.exception("Failed to register %s command list", language_code or "default")
    return done
