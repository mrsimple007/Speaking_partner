"""
Ban enforcement.

Banned Telegram IDs are kept in an in-memory set so checking a ban costs
no DB round trip per update. The set is loaded at startup, updated by
/admin ban|unban, and refreshed periodically (see main.py) in case the DB
is edited directly.

`ban_guard` runs in handler group -2 (before everything else, including
the in-chat relay) and stops processing for banned users.
"""
import logging
from typing import Iterable

from telegram import Update
from telegram.ext import ApplicationHandlerStop, ContextTypes, TypeHandler

from bot import config
from bot.translations import t

logger = logging.getLogger(__name__)


class BannedCache:
    def __init__(self) -> None:
        self._ids: set = set()

    def is_banned(self, telegram_id: int) -> bool:
        return telegram_id in self._ids

    def add(self, telegram_id: int) -> None:
        self._ids.add(telegram_id)

    def remove(self, telegram_id: int) -> None:
        self._ids.discard(telegram_id)

    def replace(self, telegram_ids: Iterable[int]) -> None:
        self._ids = set(telegram_ids)

    def __len__(self) -> int:
        return len(self._ids)


banned_cache = BannedCache()


async def ban_guard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user is None or user.id in config.ADMIN_IDS or not banned_cache.is_banned(user.id):
        return

    # Never block a completed Stars payment: the money is already taken,
    # so it must still be recorded.
    if update.message and update.message.successful_payment:
        return

    lang = user.language_code if user.language_code in ("uz", "ru", "en") else "en"
    text = t("banned_notice", lang)
    try:
        if update.callback_query:
            await update.callback_query.answer(text, show_alert=True)
        elif update.pre_checkout_query:
            await update.pre_checkout_query.answer(ok=False, error_message=text)
        elif update.message:
            await update.message.reply_text(text)
    except Exception:
        logger.debug("Failed to send ban notice to %s", user.id, exc_info=True)

    raise ApplicationHandlerStop


def ban_guard_handler() -> TypeHandler:
    return TypeHandler(Update, ban_guard)
