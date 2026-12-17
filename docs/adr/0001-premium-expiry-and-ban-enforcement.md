# ADR 0001 — Premium expiry and ban enforcement

Date: 2026-12-17 · Status: Accepted

## Context

`lingo_users.premium` was set on payment and never cleared, and
`lingo_users.banned` was set by admins but never checked. Both need
enforcing without adding DB round trips to every update: the bot
processes updates one at a time, so per-update latency hurts every user.

## Decision

**Premium:** `premium_until` is the source of truth. Code checks
`is_premium_active(user)` (flag AND `premium_until` in the future) on the
user row it already loaded. A periodic job also clears the flag in the DB
so stats and SQL queries stay correct. Renewals extend from
`max(now, premium_until)`.

**Bans:** an in-memory set of banned Telegram IDs, checked by a
`TypeHandler` in group -2. The set is loaded at startup, updated on
`/admin ban|unban`, and re-synced every `MAINTENANCE_INTERVAL_SECONDS`.

## Alternatives considered

- *DB lookup per update for bans* — correct immediately, but adds a
  Supabase round trip to every message and button press. Rejected.
- *Postgres cron to expire Premium only* — needs pg_cron setup outside
  the repo, and leaves a window where the flag is stale. The read-time
  check covers that window anyway, so the in-bot job is enough.

## Consequences

- A ban made directly in the DB takes effect within one maintenance
  interval (default 10 min); bans via `/admin` take effect immediately.
- Single-process assumption, same as the existing in-memory matching
  engine. Moving to multiple workers needs a shared cache (e.g. Redis).
