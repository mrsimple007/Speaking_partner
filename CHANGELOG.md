# Changelog

## [Unreleased]

### Added — localized command menu
- The bot registers its "/" command list at startup in English (default), Uzbek and Russian (`bot/commands.py`). No BotFather `/setcommands` needed.

### Added — AI partner, topics, weekly stats, speaking club
- 🤖 AI speaking partner (Gemini, text): offered after 30 s of searching and from the main menu; replies in the learning language at the user's level with ✏️ corrections. Free users: 15 AI messages/day; Premium unlimited. Message text is never stored.
- 💡 Topic cards in human and AI chats, written by Gemini in the learning language at the user's level, with a built-in fallback list.
- 📊 Weekly stats image card (Sundays 19:00 Tashkent) and `/stats`, with opt-out.
- 🎉 "You're all set" image card after onboarding.
- 👥 Speaking-club button in the menu and a club announcement option in `/send` (`COMMUNITY_GROUP_URL`).
- Migration `002_ai_usage_weekly_stats.sql`.

### Fixed
- `requirements.txt`: missing newline glued `uvicorn` and `google-genai` onto one line, failing the Railway build. Added a test that the file parses.

### Changed
- With AI enabled, long waits get the AI offer instead of being paired with anyone after 45 s.
- Friendlier searching / partner-found texts (topic tip, AI hint).

### Fixed
- Card payments: admins are notified again (`NOTIFICATION_ADMIN_IDS` was undefined); user-supplied text is HTML-escaped in admin messages.
- Premium now expires at `premium_until`; renewals stack on remaining time.
- Banned users are blocked from using the bot; banning ends their active chat.
- A match no longer freezes the bot for ~6 s; handlers no longer make blocking DB calls.
- Onboarding assigns interests that exist in the DB.
- Admin stats show confirmed revenue per currency (was always 0).
- Delete account works (requires migration `001_user_delete_cascade.sql`) and reports failures.
- Chats close when the partner has blocked the bot.
- `sql/supabase_schema.sql` runs again (invalid `#` comment) and now creates every column/table the code uses (`lingo_referrals`, referral/filter/name columns), with delete rules matching migration 001 and RLS on all tables.

### Security
- Starting a chat from a swipe match now requires being a participant of that match (forged `matchchat:start` callbacks could open a chat with any user). Searching/banned partners can't be pulled into a chat; chat start is atomic.
- Swipes on yourself or on non-existent users are rejected.
- Swipe chats no longer write message logs / end reasons / report ids against unrelated `lingo_matches` rows.

### Added
- `NOTIFICATION_ADMIN_IDS`, `MAINTENANCE_INTERVAL_SECONDS` env vars.
- Test suite (`tests/`, run with `python3 -m pytest`).

See `docs/changes/2026-12-17-must-fix-bugs.md` and `docs/changes/2026-12-17-match-chat-access.md`.
