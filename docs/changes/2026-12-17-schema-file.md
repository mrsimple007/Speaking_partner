# 2026-12-17 — Make `sql/supabase_schema.sql` runnable and complete

## What & why
- **Syntax:** `# SWIPE` is not a SQL comment, so the script aborted partway. Replaced with `--` section headers.
- **Missing objects:** the code uses columns and a table the file never created, so a fresh project built from it broke on the first `/start`. Added (all `if not exists`):
  `lingo_users.first_name, last_name, username, filter_gender, filter_interests (text[]), referral_code (unique), referral_count`, the `lingo_referrals` table (one row per referred user), and a leaderboard index.
- **Delete rules:** table definitions now use the same `on delete cascade / set null` as migration 001, so fresh installs match migrated databases. `lingo_payments.user_id` is nullable (kept for revenue history).
- **RLS:** enabled on `lingo_interests`, `lingo_user_interests`, `lingo_referrals`, `lingo_swipes`, `lingo_swipe_matches` (no public policies; the bot uses the service_role key, which bypasses RLS).

## Effect on the existing database
Re-running the file is safe: existing tables and columns are skipped. It does **not** change existing foreign keys — run `sql/migrations/001_user_delete_cascade.sql` for that. Note: enabling RLS on the five tables above blocks the anon/public key from reading them; the bot is unaffected.

## How to test
- Parsed with the Postgres parser (pglast / libpg_query): 42 statements, no errors. Not yet executed against a real database.
- Manual: create a scratch Supabase project, run the file, point a test bot at it, complete `/start`, open `/invite`, set Premium filters, swipe, delete the account.

## Rollback
`git revert` the commit. Running the file adds only objects; to undo on a DB, drop the added columns/table manually (not recommended once the bot uses them).
