# 2026-12-17 — AI partner, topic cards, weekly stats, speaking club

Branch: `feature/ai-partner-topics-stats`

## What & why
| Feature | Where |
|---|---|
| 🤖 AI partner (Gemini, text). Offered after `AI_OFFER_AFTER_SECONDS` of searching (once per wait) and from the main menu. Replies in the learning language at the user's level, with ✏️ corrections; 💡 Topic / 🔍 Find a person / ⏹ End controls; `/stop` also ends it. 15 free messages/day, Premium unlimited. Idle sessions close after 30 min. | `bot/gemini.py`, `bot/ai_partner.py`, `bot/handlers/ai_chat.py`, `bot/handlers/matching.py`, `bot/handlers/chat.py` |
| 💡 Topic cards in human chats (sent to both, in the requester's learning language) and AI chats (AI then asks the first question). Gemini-written, with a built-in English fallback by level band; 10 s cooldown per chat. | `bot/topics.py`, `bot/handlers/ai_chat.py` |
| 📊 Weekly stats: image card + caption on Sundays 19:00 Tashkent to users active that week; `/stats` any time; 🔕 opt-out button. Counts queue chats, minutes, messages, AI messages, day streak. | `bot/stats.py`, `bot/cards.py`, `bot/handlers/stats.py` |
| 🎉 Welcome image after onboarding; friendlier searching / partner-found texts. | `bot/cards.py`, `bot/handlers/onboarding.py`, `bot/translations.py` |
| 👥 Speaking club: menu button + `/send` → "Announce speaking club" (and a test-to-me option). | `bot/keyboards.py`, `bot/handlers/broadcast.py` |

Fonts: DejaVu Sans bundled in `bot/assets/fonts` (free licence included) so
cards render Latin + Cyrillic on any server.

## Deploy steps (order matters)
1. Back up the DB, then run `sql/migrations/002_ai_usage_weekly_stats.sql`.
2. `pip install -r requirements.txt` (adds `google-genai`, `Pillow`).
3. Set `GEMINI_API_KEY` in the host's secrets (not in the repo). Optional:
   `COMMUNITY_GROUP_URL`, `AI_FREE_DAILY_MESSAGES`, `GEMINI_MODEL`.
4. Deploy. Startup log shows `AI partner: enabled (model=...)`.
5. Create the Telegram group, put its link in `COMMUNITY_GROUP_URL`, redeploy,
   then `/send` → 🧪 test club announcement → 👥 announce.

If step 1 is skipped: AI usage can't be counted (limit fails open, errors
logged) and the weekly job fails. Without step 3 the bot runs as before.

## How to test
- Automated: `python3 -m pytest -q` (86 tests, no network).
- Manual on a test bot with a real key:
  - Search with one account → after ~30 s the AI offer appears → tap it →
    intro + 🤖 greeting in the learning language. Write with a mistake →
    reply starts with ✏️ correction.
  - 💡 Topic in AI chat → card + AI question. In a human chat → both sides get it;
    pressing again within 10 s shows the cooldown.
  - Set `AI_FREE_DAILY_MESSAGES=3` → after 3 replies the limit message shows
    with Find partner / Premium buttons.
  - `/stats` after a few chats → image card; 🔕 → off; `/stats` → 🔔 back on.
  - Weekly job: temporarily call `weekly_stats_job` from an admin command or
    lower the schedule on a test bot.
  - Finish onboarding with a new account → welcome image.
- Not yet tested against the real Gemini API or a real database.

## Rollback
- Code: revert the merge; redeploy.
- DB: `sql/migrations/002_ai_usage_weekly_stats.rollback.sql` (deletes AI usage
  counts and stats opt-outs).
- Quick kill switch without a deploy: unset `GEMINI_API_KEY` and restart.
