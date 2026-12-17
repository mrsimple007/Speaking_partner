-- ============================================================
-- 001 — let "Delete account" actually delete a user
--
-- Before: lingo_matches / lingo_messages / lingo_reports / lingo_payments
-- referenced lingo_users(id) with the default ON DELETE NO ACTION, so
-- deleting anyone who had ever matched failed with a FK violation.
--
-- After:
--   matches, messages, reports, referrals  -> ON DELETE CASCADE
--   reports.match_id                       -> ON DELETE SET NULL
--   payments.user_id                       -> ON DELETE SET NULL
--                                             (revenue history is kept)
--
-- Constraint names are looked up, not assumed, so this works whatever
-- Postgres named them. Safe to run more than once.
-- Rollback: sql/migrations/001_user_delete_cascade.rollback.sql
-- ============================================================
begin;

create or replace function pg_temp.replace_fk(
    p_table text, p_column text, p_ref_table text, p_on_delete text
) returns void language plpgsql as $$
declare
    con record;
begin
    if to_regclass(p_table) is null then
        raise notice 'skip %.%: table does not exist', p_table, p_column;
        return;
    end if;
    if not exists (
        select 1 from information_schema.columns
        where table_schema = 'public' and table_name = p_table and column_name = p_column
    ) then
        raise notice 'skip %.%: column does not exist', p_table, p_column;
        return;
    end if;

    for con in
        select c.conname
        from pg_constraint c
        join pg_attribute a on a.attrelid = c.conrelid and a.attnum = any (c.conkey)
        where c.contype = 'f'
          and c.conrelid = p_table::regclass
          and c.confrelid = p_ref_table::regclass
          and a.attname = p_column
          and array_length(c.conkey, 1) = 1
    loop
        execute format('alter table %I drop constraint %I', p_table, con.conname);
    end loop;

    execute format(
        'alter table %I add constraint %I foreign key (%I) references %I(id) on delete %s',
        p_table, p_table || '_' || p_column || '_fkey', p_column, p_ref_table, p_on_delete
    );
end;
$$;

select pg_temp.replace_fk('lingo_matches',  'user1_id',    'lingo_users',   'cascade');
select pg_temp.replace_fk('lingo_matches',  'user2_id',    'lingo_users',   'cascade');
select pg_temp.replace_fk('lingo_messages', 'sender_id',   'lingo_users',   'cascade');
select pg_temp.replace_fk('lingo_reports',  'reporter_id', 'lingo_users',   'cascade');
select pg_temp.replace_fk('lingo_reports',  'reported_id', 'lingo_users',   'cascade');
select pg_temp.replace_fk('lingo_reports',  'match_id',    'lingo_matches', 'set null');

alter table lingo_payments alter column user_id drop not null;
select pg_temp.replace_fk('lingo_payments', 'user_id',     'lingo_users',   'set null');

-- lingo_referrals is not in supabase_schema.sql; handled only if present.
select pg_temp.replace_fk('lingo_referrals', 'referrer_id', 'lingo_users',  'cascade');
select pg_temp.replace_fk('lingo_referrals', 'referred_id', 'lingo_users',  'cascade');

commit;
