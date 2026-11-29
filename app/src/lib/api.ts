import Constants from 'expo-constants';

import type { Profile } from './store';

// The backend's base URL comes from app.json -> expo.extra.apiUrl. With no URL the app runs
// in demo mode with sample data, which is what the explainer reel is recorded from.
const API_URL: string | undefined = Constants.expoConfig?.extra?.apiUrl || undefined;
export const DEMO = !API_URL;

export type Reel = {
  id: string;
  title: string;
  format: 'own_clip' | 'photo_motion' | 'ai_video';
  status: 'rendering' | 'awaiting_approval' | 'scheduled' | 'posted' | 'rejected';
  videoUrl?: string;
  hook: string;
  caption: string;
  qcPassed: boolean;
  qcNotes: string[];
  scheduledFor?: string;
  permalink?: string;
};

export type Dashboard = {
  username: string;
  followers: number;
  followersChange: number;
  reach7d: number;
  repliesSent7d: number;
  reels: Reel[];
  insight: string;
};

const SAMPLE_VIDEO =
  'https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4';

const demo: Dashboard = {
  username: 'your.page',
  followers: 1240,
  followersChange: 86,
  reach7d: 18400,
  repliesSent7d: 132,
  insight:
    'Your street-food reels get 6x the shares of anything else. Next week: 2 more, posted at 1 pm.',
  reels: [
    {
      id: 'r1', title: 'Vada Pav, Dadar', format: 'own_clip', status: 'awaiting_approval',
      videoUrl: SAMPLE_VIDEO, hook: 'Dadar ka 15 rupaye wala vada pav?',
      caption: 'Mumbai ka asli swaad 🍔 Send this to your vada pav buddy!',
      qcPassed: true, qcNotes: [],
    },
    {
      id: 'r2', title: 'Kathi Roll, Kolkata', format: 'ai_video', status: 'scheduled',
      videoUrl: SAMPLE_VIDEO, hook: 'Kolkata wala kathi roll ghar pe?', caption: '',
      qcPassed: true, qcNotes: [], scheduledFor: 'Sun 1:07 pm',
    },
    {
      id: 'r3', title: 'Pav Bhaji, Juhu', format: 'photo_motion', status: 'posted',
      hook: 'Butter wali pav bhaji', caption: '', qcPassed: true, qcNotes: [],
      permalink: 'https://instagram.com/',
    },
  ],
};

// The Supabase session token (set by the sign-in screen once Supabase Auth is wired in).
let sessionToken = '';
export function setSession(token: string) { sessionToken = token; }

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${sessionToken}`,
      ...(init?.headers ?? {}) },
  });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json() as Promise<T>;
}

export const api = {
  async dashboard(): Promise<Dashboard> {
    return DEMO ? demo : call<Dashboard>('/me/dashboard');
  },
  async reel(id: string): Promise<Reel | undefined> {
    return DEMO ? demo.reels.find(r => r.id === id) : call<Reel>(`/reels/${id}`);
  },
  async decide(id: string, decision: 'approve' | 'reject'): Promise<void> {
    if (DEMO) {
      const r = demo.reels.find(x => x.id === id);
      if (r) r.status = decision === 'approve' ? 'posted' : 'rejected';
      return;
    }
    await call(`/reels/${id}/${decision}`, { method: 'POST' });
  },
  async saveProfile(p: Partial<Profile>): Promise<void> {
    if (!DEMO) await call('/me/profile', { method: 'POST', body: JSON.stringify(p) });
  },
  /** URL that starts Instagram's login; the backend redirects back to `returnTo`. */
  async instagramConnectUrl(returnTo: string): Promise<string | null> {
    if (DEMO) return null;
    const { url } = await call<{ url: string }>('/instagram/start',
      { method: 'POST', body: JSON.stringify({ return_to: returnTo }) });
    return url;
  },
  async uploadClip(uri: string, note: string): Promise<void> {
    if (DEMO) return;
    const { uploadUrl, clipId } = await call<{ uploadUrl: string; clipId: string }>(
      '/clips', { method: 'POST', body: JSON.stringify({ note }) });
    const file = await fetch(uri);
    await fetch(uploadUrl, { method: 'PUT', body: await file.blob(),
      headers: { 'Content-Type': 'video/mp4' } });
    await call(`/clips/${clipId}/edit`, { method: 'POST' });
  },
  async makeReelNow(): Promise<void> {
    if (!DEMO) await call('/reels', { method: 'POST' });
  },
  async registerPush(token: string): Promise<void> {
    if (!DEMO) await call('/me/push-token', { method: 'POST', body: JSON.stringify({ token }) });
  },
};
