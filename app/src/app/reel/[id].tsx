import { router, useLocalSearchParams } from 'expo-router';
import { useVideoPlayer, VideoView } from 'expo-video';
import { useEffect, useState } from 'react';
import { View } from 'react-native';

import { Body, Button, Card, Label, Screen, Title } from '@/components/ui';
import { api, type Reel } from '@/lib/api';

function Player({ url }: { url: string }) {
  const player = useVideoPlayer(url, p => { p.loop = true; p.play(); });
  return <VideoView player={player} nativeControls contentFit="cover"
    style={{ width: '100%', aspectRatio: 9 / 16, borderRadius: 16, overflow: 'hidden' }} />;
}

export default function ReelPreview() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const [reel, setReel] = useState<Reel | null>(null);
  useEffect(() => { api.reel(id).then(r => setReel(r ?? null)); }, [id]);
  if (!reel) return <Screen><Body muted>Loading…</Body></Screen>;
  const decide = async (d: 'approve' | 'reject') => { await api.decide(reel.id, d); router.back(); };
  return (
    <Screen>
      <Title sub={`“${reel.hook}”`}>{reel.title}</Title>
      {reel.videoUrl ? <Player url={reel.videoUrl} /> : null}
      <Label>Caption</Label>
      <Card><Body>{reel.caption || '—'}</Body></Card>
      <Label>Quality check</Label>
      <Card>
        <Body>{reel.qcPassed ? '✅ Passed' : '⚠️ Flagged'}</Body>
        {reel.qcNotes.map(n => <Body key={n} muted>• {n}</Body>)}
      </Card>
      {reel.status === 'awaiting_approval' ? (
        <View style={{ flexDirection: 'row', gap: 10 }}>
          <View style={{ flex: 1 }}><Button title="Approve & post" onPress={() => decide('approve')} /></View>
          <View style={{ flex: 1 }}><Button title="Reject" kind="secondary" onPress={() => decide('reject')} /></View>
        </View>
      ) : <Body muted>Status: {reel.status}</Body>}
    </Screen>
  );
}
