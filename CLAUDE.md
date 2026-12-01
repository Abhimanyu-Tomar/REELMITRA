# ReelMitra (working name)

A mobile app (Expo: Android + iOS) that connects any creator's Instagram to an AI agent:
it edits the creator's own clips into reels, makes realistic reels for their niche, posts
only what the creator approves (push notification with Approve / Reject), replies to
comments and DMs, and learns from insights. Built from **Chef** (`Abhimanyu-Tomar/chef`,
private), the agent behind the owner's food page. README.md has the full picture and the
launch checklist.

## Layout
- `app/` Expo app (SDK 58, expo-router, TypeScript). Demo mode with sample data while
  `expo.extra.apiUrl` is empty. Check: `cd app && npx tsc --noEmit && npx expo lint`.
  Expo changes every SDK: read the versioned docs (https://docs.expo.dev/versions/v58.0.0/)
  before using an Expo API; install packages with `npx expo install`.
- `backend/` FastAPI API (`app/main.py`) + worker (`app/worker.py`), Supabase via REST,
  Instagram API with Instagram Login (`app/instagram.py`), Expo push (`app/push.py`).
- `engine/` the reel engine: `chef_agent.py` is a copy of Chef's agent; `pipeline.py` and
  `planner.py` drive it per creator with `niches/*.json`. Chef keeps settings in a module-level
  CONFIG, so the worker runs one job at a time.
- `supabase/migrations/` schema with row-level security. `site/` landing page + legal pages
  (published to GitHub Pages by `.github/workflows/site.yml`). `marketing/` reel script, ads plan.

## Rules
- The repo is **public**: never commit secrets, keys, tokens or personal data. Secrets go in
  the hosting provider's settings or GitHub repository secrets.
- Never repost other creators' content; only the creator's own clips or generated reels.
- Never automate cold DMs, follows or likes. Every reel waits for the creator's approval by
  default. AI-made reels are labelled as AI; no medical, financial or miracle claims.
- Rendering costs real money (Replicate): no test renders unless the owner asks.
- The owner works from a phone: keep replies short and plain.

## Status
_Updated 1 Dec 2026._
- v0 pushed: onboarding, Home (approvals, stats), Create (clip → reel), Settings, reel
  preview; backend API + worker; engine tested on a beauty page with stand-in renders.
- 30 Nov: email-code sign-in (Supabase Auth; skipped in demo mode); comment and DM
  auto-replies with keyword DMs (`backend/app/replies.py`, a `reply` job every 30 minutes per
  creator; brand DMs become push notifications). Tested with stand-in Instagram data.
- 30 Nov: daily insights per creator (`backend/app/insights.py`, 23:00 IST): account
  numbers, per-reel stats, busiest hours, Claude's summary and actions; stored in `insights`
  (migration 0003), shown on Home, sent as a notification, and fed into the next reel's plan.
- Website live at https://abhimanyu-tomar.github.io/REELMITRA/ (privacy, terms, data deletion).
  Public contact email (owner's choice, on the legal pages): reelmitra.app@gmail.com.
- 1 Dec: Meta developer app "ReelMitra" created (use case Other, type Business) with the
  Instagram product (API setup with Instagram login); the owner's Instagram account is added
  for testing. Business login redirect / deauthorize / data-deletion URLs wait for the hosted
  backend. App secret stays with the owner (goes into the backend host's settings only).
  Instagram App ID (public, the backend's IG_APP_ID): 29240061785656808.
- 1 Dec: Supabase project `qdkemisjtkxixqvecruc` (Mumbai). Its URL and anon key are in
  app/app.json and site/index.html (public by design; RLS protects data). The service_role
  key never goes in the repo or chat. `supabase/setup.sql` = all migrations, run once in the
  SQL Editor. Backend auth checks sessions via Supabase Auth (/auth/v1/user), so it works with
  legacy or new key formats.
- 1 Dec: database set up and verified (9 tables, RLS on all, claim_job, private buckets
  `reels`/`clips`, waitlist insert from the site works). Auth: 6-digit email codes, site_url
  set. A Supabase access token is saved on the owner's Default cloud environment (injected
  for api.supabase.com), so sessions can use the Management API
  (`/v1/projects/qdkemisjtkxixqvecruc/...`). Email templates can't change on the free plan
  until custom SMTP is on: the owner sets Gmail SMTP (app password) in the dashboard, then a
  session sets both templates (magic link/OTP + confirm sign-up) to show {{ .Token }}.
- 1 Dec: custom SMTP (Gmail, reelmitra.app@gmail.com) is set and both templates show the
  6-digit code, but a test send failed ("Error sending confirmation email"): the Gmail app
  password needs redoing by the owner (2-Step Verification on, 16 letters without spaces).
- 1 Dec: web demo (sample data, no sign-in: EXPO_PUBLIC_DEMO=1) is built by site.yml and
  published at https://abhimanyu-tomar.github.io/REELMITRA/app/ (also what Meta reviewers
  will use: Instagram Login App Review is web-only).
- 1 Dec: Dockerfile (python:3.12-slim; PROCESS=api|worker) for Railway, two services from
  one repo (README "Deploy the backend on Railway"). Checked by running the API and loading the
  worker in the container's folder layout (no Docker daemon in cloud sessions).
  TOKEN_KEY accepts any long random string (Railway ${{secret(48)}}).
- Next: owner sets the Gmail app password (SMTP) and creates the Railway services; then a
  session sets apiUrl, the Meta business-login URLs, and tests with the owner's account.
- Owner to-dos: business verification + App Review (gates launch);
  Supabase, Expo, Play and Apple accounts; ReelMitra Instagram account.
