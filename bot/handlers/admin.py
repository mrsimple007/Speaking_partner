"""
Admin commands — only work for telegram IDs listed in ADMIN_IDS.
/admin                 — show stats dashboard
/admin ban <id>        — ban a user by their Telegram ID
/admin unban <id>      — lift a ban
/admin payments        — list pending manual payments
/admin broadcast <msg> — send a text message to every non-banned user
"""
import asyncio

from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from bot import db, config, keyboards
from bot.bans import banned_cache
from bot.queue_manager import engine
from bot.ai_partner import ai_sessions
from bot.translations import t

import logging
logger = logging.getLogger(__name__)


def _require_admin(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id not in config.ADMIN_IDS:
            logger.warning("Unauthorized /admin attempt by telegram_id=%s", user_id)
            return
        logger.info("Admin command by telegram_id=%s: args=%s", user_id, context.args)
        await func(update, context)
    return wrapper


def _parse_target_id(args: list):
    try:
        return int(args[1])
    except (IndexError, ValueError):
        return None


def _format_amount(amount: float) -> str:
    return f"{int(amount):,}" if float(amount).is_integer() else f"{amount:,.2f}"


async def _kick_from_chat(context: ContextTypes.DEFAULT_TYPE, target_id: int) -> None:
    """Removes a just-banned user from the queue and any active chat,
    and tells their partner the chat is over."""
    await engine.remove_from_queue(target_id)
    chat_info = await engine.end_chat(target_id)
    if not chat_info:
        return
    partner_id = chat_info["partner_id"]
    if chat_info.get("source") == "queue" and chat_info.get("match_id"):
        await db.end_match_async(chat_info["match_id"], "report")
    await db.set_status_async(partner_id, "idle")
    partner = await db.get_user_by_telegram_id_async(partner_id)
    partner_lang = partner.get("ui_language", "en") if partner else "en"
    try:
        await context.bot.send_message(
            chat_id=partner_id,
            text=t("partner_left", partner_lang),
            reply_markup=keyboards.find_and_settings_keyboard(partner_lang),
        )
    except Exception:
        logger.debug("Could not notify partner %s of ban", partner_id, exc_info=True)


async def _run_text_broadcast(context: ContextTypes.DEFAULT_TYPE, admin_chat_id: int, msg: str) -> None:
    recipients = await db.get_unbanned_telegram_ids_async()
    sent = 0
    for tg_id in recipients:
        try:
            await context.bot.send_message(chat_id=tg_id, text=msg)
            sent += 1
        except Exception:
            pass
        await asyncio.sleep(0.05)  # stay under Telegram's ~30 msg/s limit
    await context.bot.send_message(
        chat_id=admin_chat_id, text=f"✅ Broadcast sent to {sent}/{len(recipients)} users."
    )


@_require_admin
async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args or []
    if not args:
        stats, totals = await asyncio.gather(
            db.get_admin_stats_async(), db.get_confirmed_payment_totals_async()
        )

        lines = [
            "📊 *LingoMatch Admin Stats*",
            f"Total users: {stats.get('total_users', 0)}",
            f"Active (24h): {stats.get('active_users_24h', 0)}",
            f"Premium users: {stats.get('premium_users', 0)}",
            f"Matches today: {stats.get('matches_today', 0)}",
            f"Avg chat duration: {int(stats.get('avg_chat_duration_seconds') or 0)}s",
            f"Reports today: {stats.get('reports_today', 0)}",
            f"Queue size now: {len(engine._queue)}",
            f"Active chats now: {len(engine._active_chats) // 2}",
            f"AI chats now: {len(ai_sessions)}",
            f"Banned users: {len(banned_cache)}",
            "",
            "💰 Confirmed payments:",
        ]
        if not totals:
            lines.append("  none yet")
        for currency, bucket in sorted(totals.items()):
            lines.append(f"  {currency}: {bucket['count']} payments, {_format_amount(bucket['amount'])}")
        await update.message.reply_text("\n".join(lines), parse_mode="Markdown")
        return

    subcmd = args[0].lower()

    if subcmd in ("ban", "unban"):
        target_id = _parse_target_id(args)
        if target_id is None:
            await update.message.reply_text(f"Usage: /admin {subcmd} <telegram_id>")
            return
        banning = subcmd == "ban"
        updated = await db.update_user_async(
            target_id, {"banned": banning, "status": "banned" if banning else "idle"}
        )
        if not updated:
            await update.message.reply_text(f"⚠️ No user with telegram_id {target_id}.")
            return
        if banning:
            banned_cache.add(target_id)
            await _kick_from_chat(context, target_id)
        else:
            banned_cache.remove(target_id)
        await update.message.reply_text(f"✅ User {target_id} {subcmd}ned.")
        logger.info("Admin %s %sned user %s", update.effective_user.id, subcmd, target_id)

    elif subcmd == "payments":
        rows = await db.get_pending_manual_payments_async(limit=10)
        if not rows:
            await update.message.reply_text("No pending manual payments.")
            return
        lines = ["💳 *Pending manual payments*"]
        for r in rows:
            tg_id = (r.get("lingo_users") or {}).get("telegram_id", "?")
            lines.append(
                f"ID {r['id']} | User {tg_id} | {r['amount']} {r['currency']} | {r['created_at'][:10]}"
            )
        await update.message.reply_text("\n".join(lines), parse_mode="Markdown")

    elif subcmd == "broadcast" and len(args) >= 2:
        # /admin broadcast Your message here
        msg = " ".join(args[1:])
        await update.message.reply_text("⏳ Broadcast started…")
        # Background task: updates are processed one at a time, so
        # awaiting the whole send here would freeze the bot.
        context.application.create_task(
            _run_text_broadcast(context, update.effective_chat.id, msg)
        )

    else:
        await update.message.reply_text(
            "Usage:\n/admin\n/admin ban <id>\n/admin unban <id>\n/admin payments\n/admin broadcast <msg>"
        )


def admin_handler() -> CommandHandler:
    return CommandHandler("admin", admin_command)
