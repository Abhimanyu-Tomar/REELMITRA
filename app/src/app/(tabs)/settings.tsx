import { router, useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Switch, View } from 'react-native';

import { Body, Brand, Button, Card, Label, Screen, Title } from '@/components/ui';
import { FORMATS, NICHES } from '@/lib/niches';
import { loadProfile, resetProfile, type Profile } from '@/lib/store';
import { supabase } from '@/lib/supabase';

function Toggle({ title, note, initial = true }: { title: string; note: string; initial?: boolean }) {
  const [on, setOn] = useState(initial);
  return (
    <Card style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
      <View style={{ flex: 1 }}>
        <Body style={{ fontWeight: '800' }}>{title}</Body>
        <Body muted>{note}</Body>
      </View>
      <Switch value={on} onValueChange={setOn} trackColor={{ true: Brand.saffron }} />
    </Card>
  );
}

export default function Settings() {
  const [p, setP] = useState<Partial<Profile>>({});
  useFocusEffect(useCallback(() => { loadProfile().then(setP); }, []));
  const niche = NICHES.find(n => n.id === p.niche);
  return (
    <Screen>
      <Title sub={p.instagram ? `@${p.instagram}` : undefined}>Settings</Title>
      <Card>
        <Body style={{ fontWeight: '800' }}>{niche ? `${niche.emoji} ${niche.label}` : 'No niche yet'}</Body>
        <Body muted>{p.language} · {p.perWeek} reels a week · plan: {p.plan}</Body>
        <Body muted>{FORMATS.filter(f => p.formats?.includes(f.id)).map(f => f.label).join(', ')}</Body>
      </Card>
      <Label>Agent</Label>
      <Toggle title="Ask me before posting" note="Every reel waits for your Approve. Recommended." />
      <Toggle title="Auto-reply to comments" note="Friendly replies in your language, every 30 minutes." />
      <Toggle title="Answer DMs" note="Fans get answers; brand deals come to you." />
      <Toggle title="Keyword DMs" note="Comment a keyword (e.g. RECIPE) → the agent DMs the details." />
      <Toggle title="Weekly collab list" note="Pages to team up with, plus a message you send yourself." />
      <Label>Account</Label>
      <Button title="Change my setup" kind="secondary" onPress={() => router.push('/onboarding/niche')} />
      <Button title="Disconnect and start over" kind="danger" onPress={async () => {
        await resetProfile(); await supabase?.auth.signOut(); router.replace('/onboarding');
      }} />
    </Screen>
  );
}
