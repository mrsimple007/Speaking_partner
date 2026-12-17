import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
# BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN_SIMPLELEARNINGUZ", "")


SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "")


# Only this admin can press Approve / Decline
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "@admin")

# Two card numbers for manual transfers
CARD_NUMBER   = os.getenv("CARD_NUMBER",   "0000 0000 0000 0001")
CARD_NUMBER_2 = os.getenv("CARD_NUMBER_2", "0000 0000 0000 0002")

# Telegram Stars price per plan
PREMIUM_STARS = {
    "1_month":   int(os.getenv("PREMIUM_STARS_1_MONTH",  "150")),
    "3_months":  int(os.getenv("PREMIUM_STARS_3_MONTHS", "400")),
    "6_months":  int(os.getenv("PREMIUM_STARS_6_MONTHS", "700")),
    "1_year":    int(os.getenv("PREMIUM_STARS_1_YEAR",  "1100")),
}

MAX_INTERESTS = 200
WAITING_QUEUE_POLL_SECONDS = 2


# Admins allowed to use /admin (comma-separated Telegram IDs)
ADMIN_IDS = [
    int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()
]

# Admins who receive payment requests / receipts (comma-separated
# Telegram IDs). Falls back to ADMIN_IDS when not set.
NOTIFICATION_ADMIN_IDS = [
    int(x) for x in os.getenv("NOTIFICATION_ADMIN_IDS", "").split(",") if x.strip()
] or list(ADMIN_IDS)

# ── AI partner (Gemini) ─────────────────────────────────────────
# Set GEMINI_API_KEY on the host (never commit it). The google-genai SDK
# reads it from the environment itself; this module only checks that it
# is present. Without it the AI partner and AI topic cards are disabled
# and the bot keeps working.
AI_ENABLED = bool(os.getenv("GEMINI_API_KEY", "").strip())
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_TIMEOUT_SECONDS = float(os.getenv("GEMINI_TIMEOUT_SECONDS", "20"))
# Offer the "Practise with AI" button after searching this long.
AI_OFFER_AFTER_SECONDS = int(os.getenv("AI_OFFER_AFTER_SECONDS", "30"))
# AI messages per day for free users (Premium is unlimited).
AI_FREE_DAILY_MESSAGES = int(os.getenv("AI_FREE_DAILY_MESSAGES", "15"))
# Turns of conversation history sent to Gemini (older ones are dropped).
AI_HISTORY_TURNS = int(os.getenv("AI_HISTORY_TURNS", "12"))
# Minimum seconds between two topic cards in the same chat.
TOPIC_COOLDOWN_SECONDS = int(os.getenv("TOPIC_COOLDOWN_SECONDS", "10"))

# ── Community ───────────────────────────────────────────────────
# Public link to the speaking-club group, e.g. https://t.me/your_group
COMMUNITY_GROUP_URL = os.getenv("COMMUNITY_GROUP_URL", "")

# How often (seconds) to expire lapsed Premium and refresh the banned-user cache.
MAINTENANCE_INTERVAL_SECONDS = int(os.getenv("MAINTENANCE_INTERVAL_SECONDS", "600"))


REFERRAL_BADGES = [
    (100, "👑", "badge_legend"),
    (50, "🌍", "badge_global_connector"),
    (10, "🚀", "badge_community_builder"),
    (3, "📣", "badge_ambassador"),
]
 


FORCE_SUBSCRIPTION_ENABLED = "false"
 
REQUIRED_CHANNELS = [
    {
        "id": "@lingomatch",          
        "name": "LingoMatch Announcements",
        "url": "https://t.me/lingomatch",
    },
        # {
    #     'id': '@SimpleLearnUz',  
    #     'name': 'Simple Learn AI',
    #     'url': 'https://t.me/SimpleLearnUz'
    # },
    # {
    #     'id': '@uzbek_europe',  
    #     'name': 'Yevropalik o\'zbek',
    #     'url': 'https://t.me/uzbek_europe'
    # },
    # {
    #     'id': '@Muslimbek_01',
    #     'name': 'Simple Quizzer | Official',
    #     'url': 'https://t.me/muslimbek_01'
    # },

        # {
        #     'id': '@talabaga_tezkor_yordam',  
        #     'name': 'Talabalarga sifatli yordam',
        #     'url': 'https://t.me/talabaga_tezkor_yordam'
        # },

    # {
    #     'id': '@Ai_zonez',
    #     'name': 'AI yangiliklari',
    #     'url': 'https://t.me/ai_zonez'
    # },
    # {
    #     'id': '@Intellektualyoshlar',
    #     'name': 'Simple Quizzer | Official',
    #     'url': 'https://t.me/intellektualyoshlar'
    # },
]