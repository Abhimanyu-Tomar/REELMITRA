-- ReelMitra: full database setup. Paste all of this into Supabase → SQL Editor → New query → Run.
-- Generated from supabase/migrations/*.sql (run once on a new project).

-- ===== supabase/migrations/0001_init.sql =====
-- ReelMitra schema (Supabase / Postgres). Creators sign in with Supabase Auth; the backend
-- uses the service role for writes. Row-level security lets a creator read only their rows.

create table profiles (
  id uuid primary key references auth.users on delete cascade,
  niche text not null default 'other',
  topic text not null default '',
  language text not null default 'Hinglish',
  per_week int not null default 3,
  formats text[] not null default '{own_clip,photo_motion}',
  plan text not null default 'trial',
  ask_before_posting boolean not null default true,
  auto_replies boolean not null default true,
  created_at timestamptz not null default now()
);

create table instagram_accounts (
  user_id uuid primary key references profiles on delete cascade,
  ig_user_id text not null,
  username text not null,
  token_encrypted text not null,           -- Fernet-encrypted long-lived token
  token_expires_at timestamptz not null,   -- refreshed by the worker before it expires
  connected_at timestamptz not null default now()
);

create table reels (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references profiles on delete cascade,
  format text not null check (format in ('own_clip','photo_motion','ai_video')),
  status text not null default 'rendering'
    check (status in ('rendering','awaiting_approval','scheduled','posting','posted','rejected','failed')),
  title text not null default '',
  hook text not null default '',
  caption text not null default '',
  plan jsonb,
  video_path text,                          -- storage path in the 'reels' bucket
  qc jsonb,
  scheduled_for timestamptz,
  permalink text,
  error text,
  created_at timestamptz not null default now()
);

create table clips (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references profiles on delete cascade,
  storage_path text not null,
  note text not null default '',
  created_at timestamptz not null default now()
);

create table jobs (
  id bigint generated always as identity primary key,
  user_id uuid not null references profiles on delete cascade,
  kind text not null check (kind in ('make_reel','edit_clip','publish','reply','insights')),
  payload jsonb not null default '{}',
  status text not null default 'queued' check (status in ('queued','running','done','failed')),
  run_at timestamptz not null default now(),
  attempts int not null default 0,
  error text,
  created_at timestamptz not null default now()
);
create index jobs_due on jobs (status, run_at);

create table push_tokens (
  user_id uuid not null references profiles on delete cascade,
  token text not null,
  created_at timestamptz not null default now(),
  primary key (user_id, token)
);

create table credits (
  user_id uuid primary key references profiles on delete cascade,
  photo_motion int not null default 3,
  ai_video int not null default 0,
  period_end timestamptz not null default now() + interval '7 days'
);

create table waitlist (
  id bigint generated always as identity primary key,
  contact text not null,                    -- email or @instagram handle
  niche text not null default '',
  followers text not null default '',
  source text not null default '',          -- e.g. utm_source from the ad
  created_at timestamptz not null default now()
);

alter table profiles enable row level security;
alter table instagram_accounts enable row level security;
alter table reels enable row level security;
alter table clips enable row level security;
alter table jobs enable row level security;
alter table push_tokens enable row level security;
alter table credits enable row level security;
alter table waitlist enable row level security;

create policy "own profile" on profiles for select using (auth.uid() = id);
create policy "own reels" on reels for select using (auth.uid() = user_id);
create policy "own clips" on clips for select using (auth.uid() = user_id);
create policy "own credits" on credits for select using (auth.uid() = user_id);
-- instagram_accounts, jobs, push_tokens: backend only (no client policies; tokens never leave the server).
create policy "anyone can join the waitlist" on waitlist for insert to anon with check (length(contact) between 3 and 200);

insert into storage.buckets (id, name, public) values ('reels', 'reels', false), ('clips', 'clips', false)
  on conflict do nothing;

-- ===== supabase/migrations/0002_claim_job.sql =====
-- The worker takes one due job at a time; SKIP LOCKED lets several workers run safely.
create or replace function claim_job() returns setof jobs language sql as $$
  update jobs set status = 'running', attempts = attempts + 1
  where id = (
    select id from jobs where status = 'queued' and run_at <= now()
    order by run_at limit 1 for update skip locked
  )
  returning *;
$$;

-- ===== supabase/migrations/0003_insights.sql =====
-- Daily insights per creator, and the Instagram media id of each posted reel (for its stats).
alter table reels add column if not exists media_id text;

create table insights (
  id bigint generated always as identity primary key,
  user_id uuid not null references profiles on delete cascade,
  day date not null default current_date,
  followers int not null default 0,
  followers_change int,
  numbers jsonb not null default '{}',     -- reach, views, profile_views, follows...
  reels jsonb not null default '[]',       -- per-reel stats for the week
  peak_hours text not null default '',
  summary text not null default '',
  actions text not null default '',
  created_at timestamptz not null default now(),
  unique (user_id, day)
);
alter table insights enable row level security;
create policy "own insights" on insights for select using (auth.uid() = user_id);
