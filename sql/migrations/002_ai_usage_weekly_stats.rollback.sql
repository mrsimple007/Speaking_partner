-- ============================================================
-- Rollback for 002. Deletes all AI usage counts and the weekly-stats
-- opt-out choices. Deploy code without these features first.
-- ============================================================
begin;

drop index if exists idx_lingo_messages_created_at;
drop index if exists idx_lingo_matches_started_at;
alter table lingo_users drop column if exists weekly_stats_enabled;
drop table if exists lingo_ai_usage;

commit;
