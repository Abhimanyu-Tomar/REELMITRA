# ReelMitra (working name)

An app that connects any creator's Instagram (food, beauty, fitness, spirituality, art, pets,
travel...) to an AI agent that plans, makes and posts reels, replies to comments and DMs, and
learns from insights. The creator approves every reel from a phone notification.

It grew out of **Chef** (`Abhimanyu-Tomar/chef`), an agent that has run a real Hindi food page:
the reel pipeline, realism lessons, quality check and approval flow all come from there.

## What's here

| Folder | What |
|---|---|
| `app/` | The mobile app (Expo, one codebase for Android and iOS). Runs in **demo mode** with sample data until `expo.extra.apiUrl` is set. |
| `backend/` | API (FastAPI) + worker. Instagram Login, approvals, push notifications, job queue. |
| `engine/` | The reel engine: Chef's pipeline (`chef_agent.py`) driven by niche packs (`niches/*.json`) and a niche-aware planner. |
| `supabase/` | Database schema (Postgres + row-level security) and storage buckets. |
| `site/` | Landing page with waitlist, privacy policy, terms, data-deletion page (Meta needs these URLs). |
| `marketing/` | Explainer reel script and the launch ads plan. |

## How it works

1. The creator signs in, picks a niche, sets language and reels per week, and logs in with
   Instagram (official **Instagram API with Instagram Login**: no Facebook Page needed).
2. The worker schedules reels: **own clips** (the creator films, the agent edits),
   **photo-motion** (candid AI stills with motion, ~$0.50) or **AI video** (keyframes animated by
   Veo, ~$5). Every reel goes through the quality check.
3. The creator gets a push notification with **Approve / Reject** buttons. Approved reels are
   published through the Instagram API with the first comment.
4. Every 30 minutes the worker answers new comments and DMs in the creator's language;
   a comment with the niche's keyword (RECIPE, PRODUCTS, PLAN...) gets the details by DM, and
   brand DMs reach the creator as a notification.

## Run it

```bash
# App (demo mode)
cd app && npm install && npx expo start          # press w for web, or scan with Expo Go

# Backend
cd backend && pip install -r requirements.txt
cp .env.example .env                              # fill in the values below
uvicorn app.main:app --reload                     # API
python -m app.worker                              # worker (needs ffmpeg via imageio-ffmpeg)
```

Backend environment: `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `PUBLIC_URL`, `IG_APP_ID`,
`IG_APP_SECRET`, `TOKEN_KEY` (Fernet key), `STATE_SECRET`, `ANTHROPIC_API_KEY`,
`REPLICATE_API_TOKEN`.

## Deploy the backend on Railway

One image (`Dockerfile`), two services from this repo:

1. railway.com → New Project → **Deploy from GitHub repo** → REELMITRA. This first service is the
   **API**: Settings → Networking → **Generate Domain** (this is `PUBLIC_URL`).
2. Project → **Variables** (shared by both services): `SUPABASE_URL`, `SUPABASE_ANON_KEY`,
   `SUPABASE_SERVICE_KEY`, `IG_APP_ID`, `IG_APP_SECRET`, `ANTHROPIC_API_KEY`,
   `REPLICATE_API_TOKEN`, `PUBLIC_URL` (https://<the generated domain>),
   `TOKEN_KEY=${{secret(48)}}`, `STATE_SECRET=${{secret(48)}}`.
3. **New service → GitHub repo → REELMITRA** again; Variables: `PROCESS=worker`. No domain.
4. Meta → Instagram → API setup with Instagram login → Business login settings:
   OAuth redirect `PUBLIC_URL/instagram/callback`, deauthorize `PUBLIC_URL/instagram/deauthorize`,
   data deletion `PUBLIC_URL/instagram/data-deletion`.
5. Set `expo.extra.apiUrl` in `app/app.json` to `PUBLIC_URL`.

## Launch checklist

**Accounts (owner)**
- [ ] Supabase project → run `supabase/migrations/*.sql`; note the URL, anon and service keys.
- [ ] Host the backend (Railway, Render or Fly.io; the worker needs ~2 GB RAM for video).
- [ ] Expo account → `npx eas-cli@latest init` (sets `extra.eas.projectId`, needed for push).
- [ ] Google Play developer ($25 once) and Apple Developer ($99/year).
- [ ] RevenueCat for subscriptions on both stores (₹499 Creator, ₹1,499 Pro).

**Meta (start first: it takes weeks)**
- [ ] Meta developer app with the **Instagram** product, "API setup with Instagram login".
- [ ] Redirect URI `PUBLIC_URL/instagram/callback`; deauthorize `PUBLIC_URL/instagram/deauthorize`;
      data deletion `PUBLIC_URL/instagram/data-deletion`.
- [ ] Privacy policy, terms and data-deletion pages live (host `site/`).
- [ ] **Business verification** (needs a registered business: GST/Udyam or company documents).
- [ ] **App Review** for advanced access to `instagram_business_basic`,
      `instagram_business_content_publish`, `instagram_business_manage_comments`,
      `instagram_business_manage_messages`, `instagram_business_manage_insights`, with a screen
      recording of each permission in use. Until approved, only Instagram accounts added as
      testers can connect.

**Growth**
- [ ] ReelMitra Instagram account; explainer reel (`marketing/explainer-reel.md`).
- [ ] Waitlist live; ads test (`marketing/ads-plan.md`).

## Roadmap
- Done: email-code sign-in (Supabase Auth); comment/DM auto-replies and keyword DMs.
- Port Chef's daily insights and collab finder; move replies to Instagram webhooks.
- Per-creator best posting hour from insights; YouTube Shorts cross-posting.
- Admin view: queue, costs per creator, failed jobs.

## Rules carried over from Chef
- Never repost other creators' content. Only the creator's own clips or generated reels.
- Never automate cold DMs, follows or likes.
- AI-made reels are labelled as AI. No medical, financial or miracle claims (see each niche pack).
