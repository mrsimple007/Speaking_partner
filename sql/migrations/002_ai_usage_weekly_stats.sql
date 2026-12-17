-- ============================================================
-- 002 — AI partner usage + weekly stats
--
-- lingo_ai_usage: one row per user per day (Tashkent date) with the
--   number of AI messages. Counts only — message text is never stored.
-- lingo_users.weekly_stats_enabled: opt-out for the Sunday stats card.
-- Indexes for the weekly-stats date-range queries.
--
-- Safe to run more than once.
-- Rollback: sql/migrations/002_ai_usage_weekly_stats.rollback.sql
-- ============================================================
begin;

create table if not exists lingo_ai_usage (
    user_id  bigint  not null references lingo_users(id) on delete cascade,
    day      date    not null,
    messages integer not null default 0 check (messages >= 0),
    primary key (user_id, day)
);
create index if not exists idx_lingo_ai_usage_day on lingo_ai_usage(day);
alter table lingo_ai_usage enable row level security;

alter table lingo_users add column if not exists weekly_stats_enabled boolean not null default true;

create index if not exists idx_lingo_matches_started_at  on lingo_matches(started_at);
create index if not exists idx_lingo_messages_created_at on lingo_messages(created_at);

commit;
