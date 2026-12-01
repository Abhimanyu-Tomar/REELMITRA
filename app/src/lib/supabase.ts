import 'react-native-url-polyfill/auto';

import AsyncStorage from '@react-native-async-storage/async-storage';
import { createClient, type SupabaseClient } from '@supabase/supabase-js';
import Constants from 'expo-constants';

// From app.json -> expo.extra (the anon key is public by design; row-level security protects data).
// EXPO_PUBLIC_DEMO=1 (the web demo on the website) skips sign-in entirely.
const demo = process.env.EXPO_PUBLIC_DEMO === '1';
const url: string = demo ? '' : Constants.expoConfig?.extra?.supabaseUrl ?? '';
const anonKey: string = demo ? '' : Constants.expoConfig?.extra?.supabaseAnonKey ?? '';

export const supabase: SupabaseClient | null = url && anonKey
  ? createClient(url, anonKey, {
      auth: { storage: AsyncStorage, autoRefreshToken: true, persistSession: true, detectSessionInUrl: false },
    })
  : null;

export async function accessToken(): Promise<string> {
  if (!supabase) return '';
  const { data } = await supabase.auth.getSession();
  return data.session?.access_token ?? '';
}

export async function signedIn(): Promise<boolean> {
  return !supabase || Boolean(await accessToken());
}
