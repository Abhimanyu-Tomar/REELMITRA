import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

import type { Format, Language, NicheId } from './niches';

export type Profile = {
  niche: NicheId;
  topic: string;
  language: Language;
  perWeek: number;
  formats: Format[];
  instagram?: string; // @username once connected
  plan?: 'trial' | 'creator' | 'pro';
};

const KEY = 'reelmitra.profile';

// SecureStore is native-only; the web build (used for demos) falls back to localStorage.
async function getRaw(): Promise<string | null> {
  if (Platform.OS === 'web') {
    try { return globalThis.localStorage?.getItem(KEY) ?? null; } catch { return null; }
  }
  return SecureStore.getItemAsync(KEY);
}

async function setRaw(value: string): Promise<void> {
  if (Platform.OS === 'web') {
    try { globalThis.localStorage?.setItem(KEY, value); } catch { /* private mode */ }
    return;
  }
  await SecureStore.setItemAsync(KEY, value);
}

export async function loadProfile(): Promise<Partial<Profile>> {
  const raw = await getRaw();
  try { return raw ? JSON.parse(raw) : {}; } catch { return {}; }
}

export async function saveProfile(patch: Partial<Profile>): Promise<Partial<Profile>> {
  const next = { ...(await loadProfile()), ...patch };
  await setRaw(JSON.stringify(next));
  return next;
}

export async function resetProfile(): Promise<void> {
  if (Platform.OS === 'web') {
    try { globalThis.localStorage?.removeItem(KEY); } catch { /* ignore */ }
    return;
  }
  await SecureStore.deleteItemAsync(KEY);
}

export function isOnboarded(p: Partial<Profile>): boolean {
  return Boolean(p.niche && p.language && p.instagram && p.plan);
}
