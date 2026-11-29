import { router, useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Text, View } from 'react-native';

import { Body, Brand, Button, Card, Label, Screen, Stat, Title, usePalette } from '@/components/ui';
import { api, DEMO, type Dashboard, type Reel } from '@/lib/api';

const FORMAT_LABEL = { own_clip: 'Your clip', photo_motion: 'Photo-motion', ai_video: 'AI video' };
const k = (n: number) => (n >= 1000 ? `${(n / 1000).toFixed(1)}k` : `${n}`);

function ApprovalCard({ reel, onDone }: { reel: Reel; onDone: () => void }) {
  const p = usePalette();
  return (
    <Card>
      <Pressed onPress={() => router.push({ pathname: '/reel/[id]', params: { id: reel.id } })}>
        <View style={{ flexDirection: 'row', gap: 12 }}>
          <View style={{ width: 64, height: 96, borderRadius: 10, backgroundColor: Brand.saffron,
            alignItems: 'center', justifyContent: 'center' }}>
            <Text style={{ fontSize: 26 }}>▶︎</Text>
          </View>
          <View style={{ flex: 1, gap: 2 }}>
            <Body style={{ fontWeight: '800' }}>{reel.title}</Body>
            <Body muted>“{reel.hook}”</Body>
            <Text style={{ color: p.sub, fontSize: 12, marginTop: 4 }}>
              {FORMAT_LABEL[reel.format]} · {reel.qcPassed ? '✅ Quality check passed' : '⚠️ Check flagged issues'}
            </Text>
          </View>
        </View>
      </Pressed>
      <View style={{ flexDirection: 'row', gap: 10, marginTop: 12 }}>
        <View style={{ flex: 1 }}><Button title="Approve" onPress={async () => { await api.decide(reel.id, 'approve'); onDone(); }} /></View>
        <View style={{ flex: 1 }}><Button title="Reject" kind="secondary" onPress={async () => { await api.decide(reel.id, 'reject'); onDone(); }} /></View>
      </View>
    </Card>
  );
}

function Pressed({ children, onPress }: { children: React.ReactNode; onPress: () => void }) {
  return <Text onPress={onPress}>{children}</Text>;
}

export default function Home() {
  const [d, setD] = useState<Dashboard | null>(null);
  const load = useCallback(() => { api.dashboard().then(x => setD({ ...x, reels: [...x.reels] })); }, []);
  useFocusEffect(load);
  if (!d) return <Screen><Body muted>Loading…</Body></Screen>;
  const waiting = d.reels.filter(r => r.status === 'awaiting_approval');
  const upcoming = d.reels.filter(r => r.status === 'scheduled' || r.status === 'rendering');
  return (
    <Screen>
      <Title sub={`@${d.username}${DEMO ? ' · demo' : ''}`}>Namaste 👋</Title>
      <View style={{ flexDirection: 'row', gap: 10 }}>
        <Stat value={k(d.followers)} label={`followers (+${d.followersChange})`} />
        <Stat value={k(d.reach7d)} label="reach, 7 days" />
        <Stat value={`${d.repliesSent7d}`} label="replies sent" />
      </View>
      <Label>Waiting for you</Label>
      {waiting.length ? waiting.map(r => <ApprovalCard key={r.id} reel={r} onDone={load} />)
        : <Card><Body muted>Nothing to approve. The next reel will ping you.</Body></Card>}
      <Label>Coming up</Label>
      {upcoming.length ? upcoming.map(r => (
        <Card key={r.id}><Body style={{ fontWeight: '800' }}>{r.title}</Body>
          <Body muted>{FORMAT_LABEL[r.format]} · {r.status === 'rendering' ? 'being made now' : r.scheduledFor}</Body></Card>
      )) : <Card><Body muted>No reels scheduled.</Body></Card>}
      <Label>This week&apos;s insight</Label>
      <Card><Body>💡 {d.insight}</Body></Card>
      <Button title="Make a reel from my clip" kind="secondary" onPress={() => router.push('/(tabs)/create')} />
    </Screen>
  );
}
