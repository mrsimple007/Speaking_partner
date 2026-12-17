-- ============================================================
-- LangBridge MVP — Supabase / PostgreSQL schema
--
-- Safe to run on a fresh project or re-run on an existing one
-- (everything is "if not exists" / "on conflict do nothing").
-- On an EXISTING database, also run sql/migrations/*.sql in order:
-- "create table if not exists" does not change foreign keys of tables
-- that already exist.
-- ============================================================

create extension if not exists "uuid-ossp";

-- ------------------------------------------------------------
-- USERS
-- ------------------------------------------------------------
create table if not exists lingo_users (
    id              bigserial primary key,
    telegram_id     bigint unique not null,
    native_language text not null,           -- 'uz' | 'ru' | 'en' | 'tr' ...
    learning_language text,
    level           text,                     -- 'A1'..'C2' or 'native'
    gender          text,                     -- 'male' | 'female' | 'unspecified'
    ui_language     text not null default 'en', -- language of the bot interface
    premium         boolean not null default false,
    premium_until   timestamptz,
    status          text not null default 'idle', -- idle | searching | chatting | banned
    report_count    integer not null default 0,
    banned          boolean not null default false,
    banned_until    timestamptz,
    onboarding_step text default 'native_language', -- tracks where user is in onboarding
    created_at      timestamptz not null default now(),
    last_active     timestamptz not null default now()
);

create index if not exists idx_lingo_users_telegram_id on lingo_users(telegram_id);
create index if not exists idx_lingo_users_status on lingo_users(status);

-- ------------------------------------------------------------
-- INTERESTS (lookup table)
-- ------------------------------------------------------------
create table if not exists lingo_interests (
    id    serial primary key,
    code  text unique not null,   -- 'programming', 'movies', ...
    name  text not null           -- display fallback (English), UI uses translations.py
);

insert into lingo_interests (code, name) values
    ('programming','Programming'),
    ('movies','Movies'),
    ('football','Football'),
    ('chess','Chess'),
    ('music','Music'),
    ('travel','Travel'),
    ('business','Business'),
    ('reading','Reading'),
    ('anime','Anime'),
    ('cooking','Cooking'),
    ('technology','Technology'),
    ('startups','Startups')
on conflict (code) do nothing;

-- ------------------------------------------------------------
-- USER <-> INTERESTS (many-to-many, max 5 enforced in app layer)
-- ------------------------------------------------------------
create table if not exists lingo_user_interests (
    user_id     bigint not null references lingo_users(id) on delete cascade,
    interest_id integer not null references lingo_interests(id) on delete cascade,
    primary key (user_id, interest_id)
);

-- ------------------------------------------------------------
-- MATCHES (chat sessions)
-- ------------------------------------------------------------
create table if not exists lingo_matches (
    id          bigserial primary key,
    user1_id    bigint not null references lingo_users(id) on delete cascade,
    user2_id    bigint not null references lingo_users(id) on delete cascade,
    started_at  timestamptz not null default now(),
    ended_at    timestamptz,
    duration_seconds integer,
    end_reason  text  -- 'next' | 'end' | 'disconnect' | 'report'
);

create index if not exists idx_lingo_matches_user1 on lingo_matches(user1_id);
create index if not exists idx_lingo_matches_user2 on lingo_matches(user2_id);
create index if not exists idx_lingo_matches_active on lingo_matches(ended_at) where ended_at is null;

-- ------------------------------------------------------------
-- MESSAGES (metadata only — never store text content)
-- ------------------------------------------------------------
create table if not exists lingo_messages (
    id          bigserial primary key,
    match_id    bigint not null references lingo_matches(id) on delete cascade,
    sender_id   bigint not null references lingo_users(id) on delete cascade,
    created_at  timestamptz not null default now()
);

create index if not exists idx_lingo_messages_match on lingo_messages(match_id);

-- ------------------------------------------------------------
-- REPORTS
-- ------------------------------------------------------------
create table if not exists lingo_reports (
    id          bigserial primary key,
    match_id    bigint references lingo_matches(id) on delete set null,
    reporter_id bigint not null references lingo_users(id) on delete cascade,
    reported_id bigint not null references lingo_users(id) on delete cascade,
    reason      text not null, -- 'spam' | 'advertising' | 'harassment' | 'inappropriate_language' | 'other'
    comment     text,
    created_at  timestamptz not null default now()
);

create index if not exists idx_lingo_reports_reported on lingo_reports(reported_id);

-- ------------------------------------------------------------
-- PAYMENTS (Telegram Stars + manual bank/card transfer)
-- ------------------------------------------------------------
create table if not exists lingo_payments (
    id              bigserial primary key,
    user_id         bigint references lingo_users(id) on delete set null, -- kept for revenue history
    method          text not null,        -- 'telegram_stars' | 'manual_transfer'
    amount          numeric,              -- stars amount or UZS/whatever currency amount
    currency        text,                 -- 'XTR' for stars, 'UZS' for manual
    status          text not null default 'pending', -- pending | confirmed | rejected
    telegram_payment_charge_id text,      -- set for stars payments
    proof_screenshot_file_id   text,      -- telegram file_id of transfer screenshot, for manual
    admin_note      text,
    created_at      timestamptz not null default now(),
    confirmed_at    timestamptz
);

create index if not exists idx_lingo_payments_user on lingo_payments(user_id);
create index if not exists idx_lingo_payments_status on lingo_payments(status);

-- ------------------------------------------------------------
-- ADMIN STATS VIEW (basic)
-- ------------------------------------------------------------
create or replace view lingo_admin_stats as
select
    (select count(*) from lingo_users) as total_users,
    (select count(*) from lingo_users where last_active > now() - interval '24 hours') as active_users_24h,
    (select count(*) from lingo_users where premium = true) as premium_users,
    (select count(*) from lingo_matches where started_at::date = current_date) as matches_today,
    (select avg(duration_seconds) from lingo_matches where ended_at is not null) as avg_chat_duration_seconds,
    (select count(*) from lingo_reports where created_at::date = current_date) as reports_today;

-- ------------------------------------------------------------
-- Row Level Security (basic — bot uses service_role key, so RLS
-- mainly protects against anon/public key misuse if ever exposed)
-- ------------------------------------------------------------
alter table lingo_users enable row level security;
alter table lingo_matches enable row level security;
alter table lingo_messages enable row level security;
alter table lingo_reports enable row level security;
alter table lingo_payments enable row level security;

-- No public policies are created — only the service_role key
-- (used server-side by the bot) can read/write. This blocks
-- anonymous/public access entirely.



-- ------------------------------------------------------------
-- USER COLUMNS ADDED AFTER THE MVP (used by the bot code)
-- ------------------------------------------------------------
alter table lingo_users add column if not exists first_name       text default '';
alter table lingo_users add column if not exists last_name        text default '';
alter table lingo_users add column if not exists username         text default '';
alter table lingo_users add column if not exists learning_goal    text default 'general';
alter table lingo_users add column if not exists filter_gender    text;          -- premium filter: 'male' | 'female' | null = any
alter table lingo_users add column if not exists filter_interests text[] not null default '{}';  -- premium filter: interest codes
alter table lingo_users add column if not exists referral_code    text unique;   -- generated lazily on first /invite
alter table lingo_users add column if not exists referral_count   integer not null default 0;

create index if not exists idx_lingo_users_referral_count
    on lingo_users(referral_count desc) where referral_count > 0;

-- ------------------------------------------------------------
-- REFERRALS (one row per referred user)
-- ------------------------------------------------------------
create table if not exists lingo_referrals (
    id          bigserial primary key,
    referrer_id bigint not null references lingo_users(id) on delete cascade,
    referred_id bigint not null unique references lingo_users(id) on delete cascade,
    created_at  timestamptz not null default now()
);

create index if not exists idx_lingo_referrals_referrer on lingo_referrals(referrer_id);

-- ------------------------------------------------------------
-- SWIPES / DISCOVERY
-- ------------------------------------------------------------
create table if not exists lingo_swipes (
  id bigserial primary key,
  swiper_id bigint references lingo_users(id) on delete cascade,
  swiped_id bigint references lingo_users(id) on delete cascade,
  action text not null check (action in ('like','pass')),
  created_at timestamptz default now(),
  unique (swiper_id, swiped_id)
);

create table if not exists lingo_swipe_matches (
  id bigserial primary key,
  user1_id bigint references lingo_users(id) on delete cascade,
  user2_id bigint references lingo_users(id) on delete cascade,
  created_at timestamptz default now(),
  unique (user1_id, user2_id)
);

-- ------------------------------------------------------------
-- AI PARTNER USAGE + WEEKLY STATS (see migration 002)
-- ------------------------------------------------------------
create table if not exists lingo_ai_usage (
    user_id  bigint  not null references lingo_users(id) on delete cascade,
    day      date    not null,              -- Tashkent date
    messages integer not null default 0 check (messages >= 0),  -- counts only, no text
    primary key (user_id, day)
);
create index if not exists idx_lingo_ai_usage_day on lingo_ai_usage(day);

alter table lingo_users add column if not exists weekly_stats_enabled boolean not null default true;

create index if not exists idx_lingo_matches_started_at  on lingo_matches(started_at);
create index if not exists idx_lingo_messages_created_at on lingo_messages(created_at);

-- ------------------------------------------------------------
-- Row Level Security for the later tables (same policy as above:
-- no public policies, only the service_role key can read/write)
-- ------------------------------------------------------------
alter table lingo_interests      enable row level security;
alter table lingo_user_interests enable row level security;
alter table lingo_referrals      enable row level security;
alter table lingo_swipes         enable row level security;
alter table lingo_swipe_matches  enable row level security;
alter table lingo_ai_usage       enable row level security;
