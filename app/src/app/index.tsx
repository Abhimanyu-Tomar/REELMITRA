import { Redirect } from 'expo-router';
import { useEffect, useState } from 'react';

import { isOnboarded, loadProfile } from '@/lib/store';
import { signedIn } from '@/lib/supabase';

export default function Start() {
  const [target, setTarget] = useState<'/onboarding' | '/(tabs)' | null>(null);
  useEffect(() => {
    Promise.all([loadProfile(), signedIn()])
      .then(([p, ok]) => setTarget(ok && isOnboarded(p) ? '/(tabs)' : '/onboarding'));
  }, []);
  return target ? <Redirect href={target} /> : null;
}
