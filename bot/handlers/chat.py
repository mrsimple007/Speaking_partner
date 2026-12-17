"""
Handles message relay between two matched users and in-chat button actions
(Next Partner, End Chat, Report).
"""
from telegram import Update
from telegram.ext import ContextTypes, CallbackQueryHandler, MessageHandler, filters
import asyncio

from bot import db, keyboards
from bot.translations import t
from bot.queue_manager import engine
from bot.handlers.matching import _create_match_and_notify, _build_queue_entry
from bot.utils import typing
from telegram.ext import CommandHandler 

from telegram.ext import ApplicationHandlerStop
from telegram.error import Forbidden
import logging

logger = logging.getLogger(__name__)

PARTNER_PREFIX = "👤 Partner: "  # or "\n" if you want it more explicit


async def relay_priority_guard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Runs in an early handler group so an active chat can never be
    intercepted by another catch-all MessageHandler registered later
    in the default group (e.g. premium's receipt-upload handler).

    If the sender is in an active chat, relay immediately and stop all
    further handler processing for this update. Otherwise, do nothing
    and let normal handler resolution continue as before.
    """
    telegram_id = update.effective_user.id
    from bot.ai_partner import ai_sessions
    if ai_sessions.has(telegram_id):
        from bot.handlers.ai_chat import handle_ai_message
        await handle_ai_message(update, context)
        raise ApplicationHandlerStop
    if engine.is_in_chat(telegram_id):
        await relay_message(update, context)
        raise ApplicationHandlerStop

async def _log_message_if_tracked(chat_info: dict, sender_db_id: int) -> None:
    if chat_info.get("source") == "queue" and chat_info.get("match_id"):
        await db.log_message_async(chat_info["match_id"], sender_db_id)


async def _end_match_if_tracked(chat_info: dict, reason: str) -> None:
    if chat_info.get("source") == "queue" and chat_info.get("match_id"):
        await db.end_match_async(chat_info["match_id"], reason)


def priority_relay_handler():
    return MessageHandler(
        filters.ALL & ~filters.COMMAND & ~filters.UpdateType.EDITED_MESSAGE,
        relay_priority_guard,
    )

async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en") if user else "en"

    from bot.handlers.ai_chat import end_ai_session
    ai_session = await end_ai_session(telegram_id)
    if ai_session:
        await update.message.reply_text(
            t("ai_ended", lang, count=ai_session.messages_sent),
            reply_markup=keyboards.find_and_settings_keyboard(lang),
        )
        return

    chat_info = await engine.end_chat(telegram_id)
    if not chat_info:
        await update.message.reply_text(
            t("not_in_chat", lang), reply_markup=keyboards.main_menu_keyboard(lang)
        )
        return

    match_id, partner_id = chat_info["match_id"], chat_info["partner_id"]
    await _end_match_if_tracked(chat_info, "end")
    await asyncio.gather(
        db.set_status_async(telegram_id, "idle"),
        db.set_status_async(partner_id, "idle"),
    )

    await update.message.reply_text(
        t("chat_ended_by_you", lang), reply_markup=keyboards.main_menu_keyboard(lang)
    )
    partner_user = await db.get_user_by_telegram_id_async(partner_id)
    partner_lang = partner_user.get("ui_language", "en") if partner_user else "en"
    try:
        await context.bot.send_message(
            chat_id=partner_id,
            text=t("partner_left", partner_lang),
            reply_markup=keyboards.find_and_settings_keyboard(partner_lang),
        )
    except Exception:
        pass


# ---------------------------------------------------------------
# Message relay — forward everything the user types to their partner
# ---------------------------------------------------------------
async def relay_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    chat_info = engine.get_chat(telegram_id)

    if not chat_info:
        user = await db.get_user_by_telegram_id_async(telegram_id)
        if user:
            lang = user.get("ui_language", "en")
            await update.message.reply_text(
                t("not_in_chat", lang), reply_markup=keyboards.main_menu_keyboard(lang)
            )
        return

    partner_id = chat_info["partner_id"]
    match_id = chat_info["match_id"]
    await typing(context, partner_id)


    user = await db.get_user_by_telegram_id_async(telegram_id)
    await _log_message_if_tracked(chat_info, user["id"])
    await db.touch_last_active_async(telegram_id)

    msg = update.message
    try:
        if msg.text:
            await context.bot.send_message(chat_id=partner_id, text=f"{PARTNER_PREFIX}{msg.text}")
        elif msg.photo:
            await context.bot.send_photo(
                chat_id=partner_id,
                photo=msg.photo[-1].file_id,
                caption=f"{PARTNER_PREFIX}{msg.caption}" if msg.caption else PARTNER_PREFIX.strip(),
            )
        elif msg.sticker:
            await context.bot.send_sticker(chat_id=partner_id, sticker=msg.sticker.file_id)
        elif msg.voice:
            await context.bot.send_voice(chat_id=partner_id, voice=msg.voice.file_id)
        elif msg.video:
            await context.bot.send_video(
                chat_id=partner_id, video=msg.video.file_id,
                caption=f"{PARTNER_PREFIX}{msg.caption}" if msg.caption else PARTNER_PREFIX.strip(),
            )
        elif msg.audio:
            await context.bot.send_audio(
                chat_id=partner_id, audio=msg.audio.file_id,
                caption=f"{PARTNER_PREFIX}{msg.caption}" if msg.caption else PARTNER_PREFIX.strip(),
            )
        elif msg.document:
            await context.bot.send_document(
                chat_id=partner_id, document=msg.document.file_id,
                caption=f"{PARTNER_PREFIX}{msg.caption}" if msg.caption else PARTNER_PREFIX.strip(),
            )
        elif msg.video_note:
            await context.bot.send_video_note(chat_id=partner_id, video_note=msg.video_note.file_id)
    except Forbidden:
        # Partner blocked the bot / deleted their account: the chat can
        # never deliver again, so close it instead of leaving it open.
        await _close_chat_partner_unreachable(update, context, telegram_id)
    except Exception:
        logger.exception("Relay failed from %s to %s", telegram_id, partner_id)


async def _close_chat_partner_unreachable(update: Update, context: ContextTypes.DEFAULT_TYPE,
                                          telegram_id: int) -> None:
    chat_info = await engine.end_chat(telegram_id)
    if not chat_info:
        return  # already closed by a concurrent update
    logger.info("Partner %s unreachable; closing chat for %s", chat_info["partner_id"], telegram_id)
    await _end_match_if_tracked(chat_info, "disconnect")
    await asyncio.gather(
        db.set_status_async(telegram_id, "idle"),
        db.set_status_async(chat_info["partner_id"], "idle"),
        return_exceptions=True,
    )
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en") if user else "en"
    await update.message.reply_text(
        t("partner_unreachable", lang), reply_markup=keyboards.find_and_settings_keyboard(lang)
    )


# ---------------------------------------------------------------
# In-chat button: End Chat
# ---------------------------------------------------------------
async def end_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")

    chat_info = await engine.end_chat(telegram_id)
    if not chat_info:
        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_text(
            t("not_in_chat", lang), reply_markup=keyboards.main_menu_keyboard(lang)
        )
        return

    match_id = chat_info["match_id"]
    partner_id = chat_info["partner_id"]
    await typing(context, partner_id)

    await _end_match_if_tracked(chat_info, "end")
    await asyncio.gather(
        db.set_status_async(telegram_id, "idle"),
        db.set_status_async(partner_id, "idle"),
    )

    # Remove chat control keyboard from this user's last message
    await query.edit_message_reply_markup(reply_markup=None)
    await query.message.reply_text(
        t("chat_ended_by_you", lang), reply_markup=keyboards.find_and_settings_keyboard(lang)
    )

    # Notify partner
    partner_user = await db.get_user_by_telegram_id_async(partner_id)
    partner_lang = partner_user.get("ui_language", "en") if partner_user else "en"
    try:
        await context.bot.send_message(
            chat_id=partner_id,
            text=t("partner_left", partner_lang),
            reply_markup=keyboards.find_and_settings_keyboard(partner_lang),
        )
    except Exception:
        pass


# ---------------------------------------------------------------
# In-chat button: Next Partner
# ---------------------------------------------------------------
async def next_partner(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")

    chat_info = await engine.end_chat(telegram_id)
    if chat_info:
        match_id = chat_info["match_id"]
        partner_id = chat_info["partner_id"]

        await typing(context, partner_id)
        await _end_match_if_tracked(chat_info, "next")
        await db.set_status_async(partner_id, "idle")

        # Notify old partner that this user left
        partner_user = await db.get_user_by_telegram_id_async(partner_id)
        if partner_user:
            partner_lang = partner_user.get("ui_language", "en")
            try:
                await context.bot.send_message(
                    chat_id=partner_id,
                    text=t("partner_left", partner_lang),
                    reply_markup=keyboards.main_menu_keyboard(partner_lang),
                )
            except Exception:
                pass

    await query.edit_message_reply_markup(reply_markup=None)
    await query.message.reply_text(t("searching_new_partner", lang))
    from bot.handlers.matching import searching_text

    # Re-queue this user immediately
    await db.set_status_async(telegram_id, "searching")
    entry = await _build_queue_entry(user)
    partner_entry = await engine.add_to_queue(entry)

    if partner_entry:
        partner_user = await db.get_user_by_telegram_id_async(partner_entry.telegram_id)
        await _create_match_and_notify(context, user, partner_user)
    else:
        await query.message.reply_text(
            searching_text(lang), reply_markup=keyboards.cancel_search_keyboard(lang)
        )


# ---------------------------------------------------------------
# In-chat button: Report
# ---------------------------------------------------------------
async def report_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")

    chat_info = engine.get_chat(telegram_id)
    if not chat_info:
        return

    # Store partner id temporarily for use in reason callback
    context.user_data["report_partner_id"] = chat_info["partner_id"]
    # Only queue chats have a lingo_matches row; a swipe chat's id is a
    # lingo_swipe_matches id and must not go into lingo_reports.match_id.
    context.user_data["report_match_id"] = (
        chat_info["match_id"] if chat_info.get("source") == "queue" else None
    )

    await query.message.reply_text(
        t("report_reason_prompt", lang),
        reply_markup=keyboards.report_reasons_keyboard(lang),
    )


async def submit_report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)
    lang = user.get("ui_language", "en")

    reason = query.data.split(":")[1]
    partner_telegram_id = context.user_data.pop("report_partner_id", None)
    match_id = context.user_data.pop("report_match_id", None)

    if partner_telegram_id:
        partner_user = await db.get_user_by_telegram_id_async(partner_telegram_id)
        if partner_user:
            await db.create_report_async(
                reporter_id=user["id"],
                reported_id=partner_user["id"],
                reason=reason,
                match_id=match_id,
            )

    await query.edit_message_text(t("report_submitted", lang))

    # After report, end the chat and return to menu
    chat_info = await engine.end_chat(telegram_id)
    if chat_info:
        await _end_match_if_tracked(chat_info, "report")
        await db.set_status_async(telegram_id, "idle")

        partner_id = chat_info["partner_id"]
        await db.set_status_async(partner_id, "idle")
        try:
            partner_user = await db.get_user_by_telegram_id_async(partner_id)
            if partner_user:
                partner_lang = partner_user.get("ui_language", "en")
                await context.bot.send_message(
                    chat_id=partner_id,
                    text=t("partner_left", partner_lang),
                    reply_markup=keyboards.main_menu_keyboard(partner_lang),
                )
        except Exception:
            pass

    await query.message.reply_text(
        t("main_menu", lang), reply_markup=keyboards.main_menu_keyboard(lang)
    )


def chat_handlers() -> list:
    return [
        CallbackQueryHandler(end_chat, pattern=r"^chat:end$"),
        CallbackQueryHandler(next_partner, pattern=r"^chat:next$"),
        CallbackQueryHandler(report_prompt, pattern=r"^chat:report$"),
        CallbackQueryHandler(submit_report, pattern=r"^report_reason:"),
        CommandHandler("stop", stop_command),
        MessageHandler(
            filters.ALL & ~filters.COMMAND & ~filters.UpdateType.EDITED_MESSAGE,
            relay_message,
        ),
    ]