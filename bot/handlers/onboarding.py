from datetime import datetime

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    CallbackQueryHandler,
)

from bot import config, db, keyboards
from bot.translations import t

import logging
logger = logging.getLogger(__name__)



import random
from bot.translations import INTEREST_NAMES

RANDOM_GENDERS = ["male", "female"]   # matches gender_keyboard: "male" / "female"
# Must match lingo_interests.code in the DB (seeded in sql/supabase_schema.sql).
# Unknown codes are silently dropped by db.set_user_interests.
INTEREST_CODES = list(INTEREST_NAMES.keys())


def _random_gender() -> str:
    return random.choice(RANDOM_GENDERS)


def _random_interests(min_n: int = 2, max_n: int = 4) -> set:
    n = random.randint(min_n, max_n)
    return set(random.sample(INTEREST_CODES, min(n, len(INTEREST_CODES))))

# Conversation states
# states
CHOOSING_UI_LANG, NATIVE_LANG, LEARNING_LANG, LEVEL, LEARNING_GOAL, GENDER, INTERESTS = range(7)

# ───────────────────────────────────────────────────────────────
# NEW-USER ADMIN NOTIFICATION
# ───────────────────────────────────────────────────────────────
async def _notify_admins_new_user(context, telegram_id: int, tg_user) -> None:
    """Send a short new-user card to all notification admins."""
    try:
        # Count total users (blocking Supabase call -> off the event loop thread)
        import asyncio

        def _count_users():
            return db.supabase.table("lingo_users").select("id", count="exact").execute().count

        total = await asyncio.to_thread(_count_users) or "?"

        username = tg_user.username
        name     = tg_user.full_name or f"User_{telegram_id}"
        now      = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        text = (
            f"👤 <b>New User Joined</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆔 ID: <code>{telegram_id}</code>\n"
            f"📛 Name: {name}\n"
        )
        if username:
            text += f"🔗 Username: @{username}\n"
        text += (
            f"📅 Date: {now}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👥 Total users: <b>{total}</b>"
        )

        for admin_id in config.ADMIN_IDS:
            try:
                await context.bot.send_message(
                    chat_id=admin_id, text=text, parse_mode=ParseMode.HTML
                )
            except Exception as e:
                pass  # don't crash onboarding if admin notify fails
    except Exception:
        pass


# ───────────────────────────────────────────────────────────────
# /start
# ───────────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    telegram_id = update.effective_user.id
    user = await db.get_user_by_telegram_id_async(telegram_id)

    if user and user.get("onboarding_step") is None:
        # Already onboarded. A referral link can never be counted for
        # an existing member — but rather than silently ignoring the
        # tap, tell them why, so "why didn't my referral count" isn't
        # a mystery.
        lang = user.get("ui_language", "en")
        args = context.args
        if args and args[0].startswith("ref_"):
            code = args[0][len("ref_"):]
            own_code = user.get("referral_code")
            if own_code and code == own_code:
                await update.message.reply_text(t("referral_self_notice", lang))
            else:
                await update.message.reply_text(t("referral_already_registered", lang))

        from bot.handlers.menu import show_main_menu
        await show_main_menu(update, context, lang)
        return ConversationHandler.END

    # Referral deep link: /start ref_<CODE>. Stashed now, resolved and
    # recorded once onboarding actually completes in finish_interests()
    # so a bare /start tap alone never counts as a "successful" referral.
    args = context.args
    if args and args[0].startswith("ref_"):
        context.user_data["referral_code"] = args[0][len("ref_"):]

    # Brand-new user → show language picker and notify admins
    is_new = user is None
    await update.message.reply_text(
        "Botning ishlash tilini tanlang / Выберите язык бота / Choose language of the bot:",
        reply_markup=keyboards.ui_language_keyboard(),
    )

    if is_new:
        import asyncio
        # Fire-and-forget: admin notification shouldn't delay the new
        # user's onboarding flow.
        asyncio.create_task(_notify_admins_new_user(context, telegram_id, update.effective_user))

    return CHOOSING_UI_LANG


# ───────────────────────────────────────────────────────────────
# STEP 1 — UI language
# ───────────────────────────────────────────────────────────────
async def choose_ui_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang = query.data.split(":")[1]
    telegram_id = update.effective_user.id
    tg_user = update.effective_user

    user = await db.get_user_by_telegram_id_async(telegram_id)
    if not user:
        user = await db.create_user_async(
            telegram_id,
            ui_language=lang,
            first_name=tg_user.first_name or "",
            last_name=tg_user.last_name or "",
            username=tg_user.username or "",
        )
        logger.info("New user created: telegram_id=%s ui_language=%s", telegram_id, lang)
    else:
        await db.update_user_async(telegram_id, {"ui_language": lang})
        logger.info("Existing user updated ui_language: telegram_id=%s -> %s", telegram_id, lang)

    context.user_data["ui_language"] = lang
    context.user_data["interests_selected"] = set()

    await query.edit_message_text(f"{t('welcome', lang)}\n\n{t('start_intro', lang)}")
    await query.message.reply_text(
        t("ask_native_language", lang),
        reply_markup=keyboards.language_keyboard(lang, "native"),
    )
    return NATIVE_LANG


# ───────────────────────────────────────────────────────────────
# STEP 2 — Native language
# ───────────────────────────────────────────────────────────────
async def choose_native_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang   = context.user_data.get("ui_language", "en")
    native = query.data.split(":")[1]
    context.user_data["native_language"] = native

    await query.edit_message_text(
        t("ask_learning_language", lang),
        reply_markup=keyboards.language_keyboard(lang, "learning", show_all=True),
    )
    return LEARNING_LANG


# ───────────────────────────────────────────────────────────────
# STEP 3 — Learning language
# ───────────────────────────────────────────────────────────────
async def choose_learning_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang     = context.user_data.get("ui_language", "en")
    learning = query.data.split(":")[1]
    context.user_data["learning_language"] = learning

    await query.edit_message_text(
        t("ask_level", lang),
        reply_markup=keyboards.level_keyboard(lang),
    )
    return LEVEL


# ───────────────────────────────────────────────────────────────
# STEP 4 — Level
# ───────────────────────────────────────────────────────────────
async def choose_level(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang  = context.user_data.get("ui_language", "en")
    context.user_data["level"] = query.data.split(":")[1]

    # Gender + interests are assigned silently so onboarding ends here.
    context.user_data["gender"] = _random_gender()
    context.user_data["interests_selected"] = _random_interests()

    return await _complete_onboarding(update, context, lang)



async def choose_learning_goal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get("ui_language", "en")
    context.user_data["learning_goal"] = query.data.split(":")[1]
    await query.edit_message_text(t("ask_gender", lang), reply_markup=keyboards.gender_keyboard(lang))
    return GENDER


async def show_all_native(update, context):
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get("ui_language", "en")
    await query.edit_message_reply_markup(reply_markup=keyboards.language_keyboard(lang, "native", show_all=True))
    return NATIVE_LANG


# ───────────────────────────────────────────────────────────────
# STEP 5 — Gender
# ───────────────────────────────────────────────────────────────
async def choose_gender(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang   = context.user_data.get("ui_language", "en")
    gender = query.data.split(":")[1]
    context.user_data["gender"] = gender

    await query.edit_message_text(
        t("ask_interests", lang),
        reply_markup=keyboards.interests_keyboard(lang, context.user_data["interests_selected"]),
    )
    return INTERESTS


# ───────────────────────────────────────────────────────────────
# STEP 6 — Interests (toggles)
# ───────────────────────────────────────────────────────────────
async def toggle_interest(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query    = update.callback_query
    lang     = context.user_data.get("ui_language", "en")
    code     = query.data.split(":")[1]
    selected = context.user_data.setdefault("interests_selected", set())

    if code in selected:
        selected.discard(code)
    elif len(selected) < 5:
        selected.add(code)
    else:
        await query.answer(t("max_interests_reached", lang), show_alert=True)
        return INTERESTS

    await query.answer()
    await query.edit_message_reply_markup(
        reply_markup=keyboards.interests_keyboard(lang, selected)
    )
    return INTERESTS


async def _resolve_referral(context: ContextTypes.DEFAULT_TYPE, new_user: dict) -> None:
    """Credits whoever's referral link brought this user in, if any.
    Only called once onboarding fully completes (see finish_interests),
    so a bare /start tap can never inflate someone's referral count."""
    code = context.user_data.pop("referral_code", None)
    if not code:
        return
    try:
        referrer = await db.get_user_by_referral_code_async(code)
        if referrer:
            recorded = await db.record_referral_async(referrer["id"], new_user["id"])
            if recorded:
                logger.info(
                    "Referral recorded: referrer_id=%s referred_id=%s code=%s",
                    referrer["id"], new_user["id"], code,
                )
                from bot.referral import notify_referral_success
                await notify_referral_success(context, referrer, new_user)
    except Exception:
        # Never let a referral hiccup break onboarding for the new user.
        logger.exception("Failed to resolve/record referral code=%s", code)


async def _complete_onboarding(update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str) -> int:
    """Saves everything, resolves referral, shows the main menu."""
    query = update.callback_query
    telegram_id = update.effective_user.id

    user = await db.update_user_async(
        telegram_id,
        {
            "native_language":   context.user_data.get("native_language"),
            "learning_language": context.user_data.get("learning_language"),
            "level":             context.user_data.get("level"),
            "gender":            context.user_data.get("gender"),
            "learning_goal":     context.user_data.get("learning_goal"),
            "onboarding_step":   None,
            "status":            "idle",
        },
    )
    await db.set_user_interests_async(
        user["id"], list(context.user_data.get("interests_selected", set()))
    )
    await _resolve_referral(context, user)

    logger.info(
        "Onboarding completed: telegram_id=%s native=%s learning=%s level=%s gender=%s interests=%s",
        telegram_id,
        context.user_data.get("native_language"),
        context.user_data.get("learning_language"),
        context.user_data.get("level"),
        context.user_data.get("gender"),
        context.user_data.get("interests_selected"),
    )

    await query.edit_message_text(t("interests_saved", lang))
    await _send_welcome_card(query, context, lang)

    from bot.handlers.menu import show_main_menu
    await show_main_menu(update, context, lang)
    return ConversationHandler.END


async def _send_welcome_card(query, context, lang: str) -> None:
    """Branded 'You're all set' image. Best-effort: never blocks onboarding."""
    try:
        import asyncio
        from bot.cards import render_welcome_card
        from bot.translations import language_name
        level = context.user_data.get("level") or "-"
        level_label = t("level_native", lang) if level == "native" else level
        png = await asyncio.to_thread(
            render_welcome_card, lang,
            language_name(context.user_data.get("learning_language") or "", lang), level_label,
        )
        await query.message.reply_photo(photo=png)
    except Exception:
        logger.exception("Welcome card failed")


async def finish_interests(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get("ui_language", "en")
    return await _complete_onboarding(update, context, lang)


# ───────────────────────────────────────────────────────────────
# CONVERSATION HANDLER
# ───────────────────────────────────────────────────────────────
def build_onboarding_conversation() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSING_UI_LANG: [CallbackQueryHandler(choose_ui_language, pattern=r"^ui_lang:")],
            NATIVE_LANG: [
                CallbackQueryHandler(choose_native_language, pattern=r"^native:"),
                CallbackQueryHandler(show_all_native, pattern=r"^native_more$"),
            ],
            LEARNING_LANG:    [CallbackQueryHandler(choose_learning_language, pattern=r"^learning:")],
            LEVEL:            [CallbackQueryHandler(choose_level, pattern=r"^level:")],
            LEARNING_GOAL:    [CallbackQueryHandler(choose_learning_goal, pattern=r"^goal:")],
            GENDER:           [CallbackQueryHandler(choose_gender, pattern=r"^gender:")],
            INTERESTS: [
                CallbackQueryHandler(finish_interests, pattern=r"^interest_done$"),
                CallbackQueryHandler(toggle_interest,  pattern=r"^interest:"),
            ],
        },
        fallbacks=[CommandHandler("start", start)],
        name="onboarding",
        persistent=False,
    )