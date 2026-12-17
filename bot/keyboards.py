from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from bot import config

from bot.translations import (
    t,
    LANGUAGE_OPTIONS,
    LEVEL_OPTIONS,
    language_label,
    INTEREST_NAMES,
    interest_name,
)
COMMON_LANGUAGES = ["en", "ru", "uz", "tr", "ar"]

def language_keyboard(lang: str, field: str, show_all: bool = False) -> InlineKeyboardMarkup:
    codes = LANGUAGE_OPTIONS if show_all else COMMON_LANGUAGES
    buttons = [
        InlineKeyboardButton(language_label(c, lang), callback_data=f"{field}:{c}")
        for c in codes
    ]
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    if not show_all:
        rows.append([InlineKeyboardButton(t("other_button", lang), callback_data=f"{field}_more")])
    return InlineKeyboardMarkup(rows)

def ui_language_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton("🇺🇿 O'zbekcha", callback_data="ui_lang:uz")],
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="ui_lang:ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="ui_lang:en")],
    ]
    return InlineKeyboardMarkup(rows)


def level_keyboard(lang: str, prefix: str = "level") -> InlineKeyboardMarkup:
    rows = []
    row = []
    for level in LEVEL_OPTIONS:
        label = t("level_native", lang) if level == "native" else f"📊 {level}"
        row.append(InlineKeyboardButton(label, callback_data=f"{prefix}:{level}"))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(rows)


def gender_keyboard(lang: str, prefix: str = "gender") -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(t("gender_male", lang), callback_data=f"{prefix}:male"),
            InlineKeyboardButton(t("gender_female", lang), callback_data=f"{prefix}:female"),
        ]
    ]
    return InlineKeyboardMarkup(rows)


def interests_keyboard(lang: str, selected: set, prefix: str = "interest") -> InlineKeyboardMarkup:
    rows = []
    row = []
    for code in INTEREST_NAMES.keys():
        label = interest_name(code, lang)
        if code in selected:
            label = "✅ " + label
        row.append(InlineKeyboardButton(label, callback_data=f"{prefix}:{code}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([InlineKeyboardButton(t("done_button", lang), callback_data=f"{prefix}_done")])
    return InlineKeyboardMarkup(rows)

def main_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(t("menu_find_partner", lang), callback_data="menu:find"),
            InlineKeyboardButton(t("menu_discover", lang), callback_data="menu:discover"),
        ],
        [
            InlineKeyboardButton(t("menu_matches", lang), callback_data="menu:matches"),
            InlineKeyboardButton(t("menu_profile", lang), callback_data="menu:profile"),
        ],
        [
            InlineKeyboardButton(t("menu_invite", lang), callback_data="menu:invite"),
            InlineKeyboardButton(t("menu_premium", lang), callback_data="menu:premium"),
        ],
        [InlineKeyboardButton(t("menu_settings", lang), callback_data="menu:settings")],
    ]
    extra = []
    if config.AI_ENABLED:
        extra.append(InlineKeyboardButton(t("menu_ai_partner", lang), callback_data="ai:start"))
    if config.COMMUNITY_GROUP_URL:
        extra.append(InlineKeyboardButton(t("menu_community", lang), url=config.COMMUNITY_GROUP_URL))
    if extra:
        rows.insert(1, extra)
    return InlineKeyboardMarkup(rows)


def ai_offer_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t("ai_button_start", lang), callback_data="ai:start")],
        [InlineKeyboardButton(t("cancel_search_button", lang), callback_data="search:cancel")],
    ])


def ai_controls_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(t("ai_button_topic", lang), callback_data="topic:new"),
            InlineKeyboardButton(t("ai_button_human", lang), callback_data="ai:human"),
        ],
        [InlineKeyboardButton(t("ai_button_end", lang), callback_data="ai:end")],
    ])


def ai_limit_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t("menu_find_partner", lang), callback_data="ai:human")],
        [InlineKeyboardButton(t("menu_premium", lang), callback_data="menu:premium")],
    ])


def stats_keyboard(lang: str, enabled: bool = True) -> InlineKeyboardMarkup:
    toggle = (
        InlineKeyboardButton(t("stats_button_off", lang), callback_data="stats:off")
        if enabled else
        InlineKeyboardButton(t("stats_button_on", lang), callback_data="stats:on")
    )
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t("menu_find_partner", lang), callback_data="menu:find")],
        [toggle],
    ])


def community_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(t("community_join_button", lang), url=config.COMMUNITY_GROUP_URL)]]
    )


def share_referral_keyboard(lang: str, share_url: str) -> InlineKeyboardMarkup:
    """Single button that opens Telegram's native 'forward to a chat'
    sheet via the t.me/share/url deep link, pre-filled with the user's
    invite message so they can send it to a friend in one tap."""
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(t("share_with_friends_button", lang), url=share_url)]]
    )

def broadcast_choice_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton("📣 Send with announcement", callback_data="broadcast:full")],
        [InlineKeyboardButton("🎯 Just anketa (no announcement)", callback_data="broadcast:anketa_only")],
        [InlineKeyboardButton("🧪 Test — send to me only", callback_data="broadcast:test")],
    ]
    if config.COMMUNITY_GROUP_URL:
        rows += [
            [InlineKeyboardButton("👥 Announce speaking club", callback_data="broadcast:community")],
            [InlineKeyboardButton("🧪 Test club announcement (me only)", callback_data="broadcast:community_test")],
        ]
    return InlineKeyboardMarkup(rows)


def referral_success_keyboard(lang: str, share_url: str) -> InlineKeyboardMarkup:
    """Shown on both the 'your referral joined' and 'you joined via
    referral' notifications: keep the sharing loop going, or jump
    straight into finding a partner."""
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(t("share_with_friends_button", lang), url=share_url)],
            [InlineKeyboardButton(t("menu_find_partner", lang), callback_data="menu:find")],
        ]
    )

def find_and_settings_keyboard(lang: str) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(t("menu_find_partner", lang), callback_data="menu:find")],
        [InlineKeyboardButton(t("menu_premium", lang), callback_data="menu:premium")],
        [InlineKeyboardButton(t("menu_settings", lang), callback_data="menu:settings")],
    ]
    return InlineKeyboardMarkup(rows)


def cancel_search_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(t("cancel_search_button", lang), callback_data="search:cancel")]]
    )


def chat_controls_keyboard(lang: str) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(t("next_partner_button", lang), callback_data="chat:next"),
            InlineKeyboardButton(t("end_chat_button", lang), callback_data="chat:end"),
        ],
        [
            InlineKeyboardButton(t("ai_button_topic", lang), callback_data="topic:new"),
            InlineKeyboardButton(t("report_button", lang), callback_data="chat:report"),
        ],
    ]
    return InlineKeyboardMarkup(rows)


def report_reasons_keyboard(lang: str) -> InlineKeyboardMarkup:
    reasons = [
        ("spam", "report_reason_spam"),
        ("advertising", "report_reason_advertising"),
        ("harassment", "report_reason_harassment"),
        ("inappropriate_language", "report_reason_inappropriate"),
        ("other", "report_reason_other"),
    ]
    rows = [
        [InlineKeyboardButton(t(label_key, lang), callback_data=f"report_reason:{code}")]
        for code, label_key in reasons
    ]
    return InlineKeyboardMarkup(rows)


def premium_keyboard(lang: str) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(t("pay_with_stars_button", lang), callback_data="premium:stars")],
        [InlineKeyboardButton(t("pay_with_transfer_button", lang), callback_data="premium:transfer")],
    ]
    return InlineKeyboardMarkup(rows)


def settings_keyboard(lang: str, premium: bool = False) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(t("edit_profile_button", lang), callback_data="settings:edit_profile")],
        [InlineKeyboardButton(t("settings_change_ui_language", lang), callback_data="settings:ui_lang")],
    ]
    if premium:
        rows.append(
            [InlineKeyboardButton(t("filters_menu_button", lang), callback_data="settings:filters")]
        )
    return InlineKeyboardMarkup(rows)


def filters_gender_keyboard(lang: str, current: str = None) -> InlineKeyboardMarkup:
    current = None if current in (None, "", "any") else current

    def label(key, text_key):
        prefix = "✅ " if current == key else ""
        return prefix + t(text_key, lang)

    rows = [
        [InlineKeyboardButton(label(None, "filter_gender_any"), callback_data="filter_gender:any")],
        [
            InlineKeyboardButton(label("male", "gender_male"), callback_data="filter_gender:male"),
            InlineKeyboardButton(label("female", "gender_female"), callback_data="filter_gender:female"),
        ],
    ]
    return InlineKeyboardMarkup(rows)


def filters_interests_keyboard(lang: str, selected: set) -> InlineKeyboardMarkup:
    rows = []
    row = []
    for code in INTEREST_NAMES.keys():
        label = interest_name(code, lang)
        if code in selected:
            label = "✅ " + label
        row.append(InlineKeyboardButton(label, callback_data=f"filter_interest:{code}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([InlineKeyboardButton(t("done_button", lang), callback_data="filter_interest_done")])
    return InlineKeyboardMarkup(rows)


from bot.translations import GOAL_OPTIONS, goal_name  # add to imports at top

def swipe_keyboard(lang: str, target_user_id: int, src: str = "deck") -> InlineKeyboardMarkup:
    rows = [[
        InlineKeyboardButton(t("pass_button", lang), callback_data=f"swipe:pass:{target_user_id}:{src}"),
        InlineKeyboardButton(t("like_button", lang), callback_data=f"swipe:like:{target_user_id}:{src}"),
    ]]
    return InlineKeyboardMarkup(rows)


def match_result_keyboard(lang: str, match_id: int, compact: bool = False) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(t("start_chatting_button", lang), callback_data=f"matchchat:start:{match_id}")]]
    if not compact:
        rows.append([InlineKeyboardButton(t("keep_discovering_button", lang), callback_data="menu:discover")])
    return InlineKeyboardMarkup(rows)


def goal_keyboard(lang: str, prefix: str = "goal") -> InlineKeyboardMarkup:
    rows, row = [], []
    for code in GOAL_OPTIONS:
        row.append(InlineKeyboardButton(goal_name(code, lang), callback_data=f"{prefix}:{code}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(rows)