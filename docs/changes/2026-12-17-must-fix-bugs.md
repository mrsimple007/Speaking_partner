# 2026-12-17 — Must-fix bug batch

Branch: `fix/must-fix-bugs`

## What & why

| # | Bug | Fix |
|---|-----|-----|
| 1 | Card payments crashed: `config.NOTIFICATION_ADMIN_IDS` didn't exist, so admins were never notified and receipt submission threw. | Added `NOTIFICATION_ADMIN_IDS` env var (falls back to `ADMIN_IDS`); startup warning if empty. User names, captions and receipt text are now HTML-escaped (a `<` in a name made the admin send fail). Proof file is stored once, not once per admin. |
| 2 | Premium never expired; renewals reset the end date. | `bot/premium_utils.py`: `is_premium_active()` (checks `premium_until`) used everywhere premium is read; `compute_premium_until()` stacks renewals on remaining time. `db.activate_premium` returns the real expiry shown to the user. A maintenance job flips `premium=false` once lapsed. |
| 3 | Bans weren't enforced. | `bot/bans.py`: in-memory banned-ID cache + `ban_guard` in handler group -2. Loaded at startup, updated by `/admin ban|unban`, refreshed by the maintenance job. Banning also removes the user from queue/chat and notifies the partner. Completed Stars payments from banned users are still recorded. `/admin ban abc` no longer crashes. |
| 4 | Each match froze the whole bot ~6 s (inline `sleep` in `_notify_match`; updates are processed sequentially), and many handlers made blocking Supabase calls. | Greeting runs as a background task and is skipped if the chat ended meanwhile. All handler DB calls in menu/profile/settings/premium/admin/main now use the `_async` wrappers. `/admin broadcast` runs in the background. |
| 5 | Onboarding assigned interest codes that don't exist in the DB, so they were silently dropped. | `INTEREST_CODES` now comes from `INTEREST_NAMES` (same codes as the DB seed). |
| 6 | Admin revenue always 0 (`status="approved"` vs stored `"confirmed"`) and mixed XTR with UZS. | Query `confirmed`, totals grouped per currency, paged past Supabase's 1000-row cap. |
| 7 | Delete account failed with an FK violation for anyone who ever matched. | Migration `sql/migrations/001_user_delete_cascade.sql` (cascade / set null). Handler now reports failure to the user instead of dying silently. |
| 8 | Relay swallowed all errors; if the partner blocked the bot the chat stayed open forever. | On `Forbidden`, chat is closed for both sides (match ended with reason `disconnect`) and the sender is told. Other errors are logged and the chat stays open. |

## Deploy steps (order matters)

1. Back up the DB (Supabase → Database → Backups).
2. Run `sql/migrations/001_user_delete_cascade.sql` in the Supabase SQL editor.
3. Optionally set `NOTIFICATION_ADMIN_IDS` (defaults to `ADMIN_IDS`) and `MAINTENANCE_INTERVAL_SECONDS` (default 600).
4. Deploy the bot.

The bot works without step 2 — deletion then shows "Couldn't delete your account" instead of crashing.

## How to test

Automated: `pip install pytest && python3 -m pytest -q` (30 tests, no network).

Manual, on a test bot:
- Card payment → admins get the request with Approve/Decline; send a receipt photo → admins get it, user gets confirmation.
- Approve twice for the same user → expiry is ~2× plan length, not reset.
- Set a test user's `premium_until` to the past → profile shows ❌, filters say premium-only; within 10 min `premium` flips to false.
- `/admin ban <id>` while that user is chatting → partner gets "partner left", banned user gets the ban notice on any action. `/admin unban <id>` restores access.
- Find a partner with two accounts → other users' button presses respond immediately during the 5–6 s before the greeting.
- Partner blocks the bot, then message them → "wasn't delivered, chat ended".
- `/admin` → confirmed payments listed per currency.
- After the migration: delete an account that has matches/payments → succeeds; payment rows remain with `user_id = NULL`.

## Rollback

- Code: revert the branch's commit(s) and redeploy.
- DB: run `sql/migrations/001_user_delete_cascade.rollback.sql`. Rows already removed by cascades are not restored; `payments.user_id` stays nullable if any orphaned payment exists.

## Not changed / known limits

- Users who already lost interests to bug 5 are not backfilled.
- Existing users with `premium=true` and a past `premium_until` lose Premium on deploy (intended).
- The fake "Partner: hi" greeting is still sent (now non-blocking) — product decision pending.
- Migration was written but not executed against a database in development (no local Postgres).
