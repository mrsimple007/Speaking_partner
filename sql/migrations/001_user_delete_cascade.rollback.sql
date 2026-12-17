-- ============================================================
-- Rollback for 001 — restore ON DELETE NO ACTION on every FK that
-- 001 changed. Note: rows already removed by cascades are NOT restored,
-- and the payments.user_id NOT NULL constraint can only be re-added if
-- no payment has user_id = NULL (i.e. no account with payments was
-- deleted in the meantime) — otherwise that step is skipped with a notice.
-- ============================================================
begin;

create or replace function pg_temp.restore_fk(
    p_table text, p_column text, p_ref_table text
) returns void language plpgsql as $$
begin
    if to_regclass(p_table) is null then
        return;
    end if;
    execute format('alter table %I drop constraint if exists %I',
                   p_table, p_table || '_' || p_column || '_fkey');
    execute format('alter table %I add constraint %I foreign key (%I) references %I(id)',
                   p_table, p_table || '_' || p_column || '_fkey', p_column, p_ref_table);
end;
$$;

select pg_temp.restore_fk('lingo_matches',   'user1_id',    'lingo_users');
select pg_temp.restore_fk('lingo_matches',   'user2_id',    'lingo_users');
select pg_temp.restore_fk('lingo_messages',  'sender_id',   'lingo_users');
select pg_temp.restore_fk('lingo_reports',   'reporter_id', 'lingo_users');
select pg_temp.restore_fk('lingo_reports',   'reported_id', 'lingo_users');
select pg_temp.restore_fk('lingo_reports',   'match_id',    'lingo_matches');
select pg_temp.restore_fk('lingo_payments',  'user_id',     'lingo_users');
select pg_temp.restore_fk('lingo_referrals', 'referrer_id', 'lingo_users');
select pg_temp.restore_fk('lingo_referrals', 'referred_id', 'lingo_users');

do $$
begin
    if exists (select 1 from lingo_payments where user_id is null) then
        raise notice 'lingo_payments has NULL user_id rows; leaving user_id nullable';
    else
        alter table lingo_payments alter column user_id set not null;
    end if;
end;
$$;

commit;
