import { router } from 'expo-router';
import { Text, View } from 'react-native';

import { Body, Brand, Button, Card, Screen, usePalette } from '@/components/ui';
import { supabase } from '@/lib/supabase';

const POINTS = [
  ['🎬', 'Reels made for you', 'Edits your own clips, or makes realistic AI reels for your niche.'],
  ['✅', 'You approve every post', 'A notification with Approve / Reject. Nothing posts without you.'],
  ['💬', 'Replies while you sleep', 'Answers comments and DMs, sends recipes, plans, links.'],
  ['📈', 'Learns what works', 'Daily insights steer the next reels toward what grows you.'],
];

export default function Welcome() {
  const p = usePalette();
  return (
    <Screen>
      <View style={{ marginTop: 24, marginBottom: 8 }}>
        <Text style={{ fontSize: 15, fontWeight: '800', color: Brand.saffron, letterSpacing: 1 }}>REELMITRA</Text>
        <Text style={{ fontSize: 34, fontWeight: '900', color: p.text, letterSpacing: -1, marginTop: 6 }}>
          Your Instagram, on autopilot.
        </Text>
        <Body muted style={{ marginTop: 8, fontSize: 17 }}>
          An AI agent that plans, makes and posts reels for your page, and grows it, in a few taps.
        </Body>
      </View>
      {POINTS.map(([icon, title, text]) => (
        <Card key={title} style={{ flexDirection: 'row', gap: 14, alignItems: 'center' }}>
          <Text style={{ fontSize: 28 }}>{icon}</Text>
          <View style={{ flex: 1 }}>
            <Body style={{ fontWeight: '800' }}>{title}</Body>
            <Body muted>{text}</Body>
          </View>
        </Card>
      ))}
      <View style={{ marginTop: 12 }}>
        <Button title="Set up my page · 2 minutes" onPress={() => router.push(supabase ? '/onboarding/signin' : '/onboarding/niche')} />
      </View>
    </Screen>
  );
}
