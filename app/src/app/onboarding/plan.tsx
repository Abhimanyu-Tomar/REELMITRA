import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';

import { Body, Brand, Button, Card, Screen, Steps, Title } from '@/components/ui';
import { api } from '@/lib/api';
import { setUpNotifications } from '@/lib/notifications';
import { loadProfile, saveProfile, type Profile } from '@/lib/store';

const PLANS: { id: NonNullable<Profile['plan']>; name: string; price: string; points: string[] }[] = [
  { id: 'trial', name: 'Free trial', price: '7 days free',
    points: ['3 photo-motion reels', 'Unlimited edits of your own clips', 'Auto-replies'] },
  { id: 'creator', name: 'Creator', price: '₹499 / month',
    points: ['12 photo-motion reels', '2 AI video reels', 'Unlimited clip edits', 'Insights & collab finder'] },
  { id: 'pro', name: 'Pro', price: '₹1,499 / month',
    points: ['30 photo-motion reels', '8 AI video reels', 'Priority rendering', 'YouTube Shorts too'] },
];

export default function Plan() {
  const [plan, setPlan] = useState<Profile['plan']>('trial');
  return (
    <Screen>
      <Steps step={4} of={4} />
      <Title sub="Start free. Upgrade any time. Cancel any time.">Pick a plan</Title>
      {PLANS.map(p => (
        <Card key={p.id} onPress={() => setPlan(p.id)} selected={plan === p.id}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
            <Body style={{ fontWeight: '800', fontSize: 17 }}>{p.name}</Body>
            <Body style={{ fontWeight: '800', color: Brand.saffron }}>{p.price}</Body>
          </View>
          {p.points.map(t => <Body key={t} muted>• {t}</Body>)}
        </Card>
      ))}
      <Button title={plan === 'trial' ? 'Start free trial' : 'Continue'} onPress={async () => {
        // Paid plans go through the App Store / Play billing (RevenueCat) once the stores are set up.
        await saveProfile({ plan });
        await api.saveProfile(await loadProfile());
        await setUpNotifications().catch(() => null);
        router.replace('/(tabs)');
      }} />
    </Screen>
  );
}
