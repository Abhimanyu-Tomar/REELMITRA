import { Redirect } from 'expo-router';
import { useEffect, useState } from 'react';

import { isOnboarded, loadProfile } from '@/lib/store';

export default function Start() {
  const [target, setTarget] = useState<'/onboarding' | '/(tabs)' | null>(null);
  useEffect(() => {
    loadProfile().then(p => setTarget(isOnboarded(p) ? '/(tabs)' : '/onboarding'));
  }, []);
  return target ? <Redirect href={target} /> : null;
}
