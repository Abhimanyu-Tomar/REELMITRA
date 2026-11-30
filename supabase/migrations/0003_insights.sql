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
