# Changelog

## [Unreleased]

### Fixed
- Card payments: admins are notified again (`NOTIFICATION_ADMIN_IDS` was undefined); user-supplied text is HTML-escaped in admin messages.
- Premium now expires at `premium_until`; renewals stack on remaining time.
- Banned users are blocked from using the bot; banning ends their active chat.
- A match no longer freezes the bot for ~6 s; handlers no longer make blocking DB calls.
- Onboarding assigns interests that exist in the DB.
- Admin stats show confirmed revenue per currency (was always 0).
- Delete account works (requires migration `001_user_delete_cascade.sql`) and reports failures.
- Chats close when the partner has blocked the bot.

### Added
- `NOTIFICATION_ADMIN_IDS`, `MAINTENANCE_INTERVAL_SECONDS` env vars.
- Test suite (`tests/`, run with `python3 -m pytest`).

See `docs/changes/2026-12-17-must-fix-bugs.md`.
