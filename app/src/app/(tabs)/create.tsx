import * as ImagePicker from 'expo-image-picker';
import { useState } from 'react';
import { Alert, TextInput } from 'react-native';

import { Body, Button, Card, Label, Screen, Title, usePalette } from '@/components/ui';
import { api, DEMO } from '@/lib/api';

export default function Create() {
  const p = usePalette();
  const [clip, setClip] = useState<{ uri: string; seconds: number } | null>(null);
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);

  const pick = async () => {
    const perm = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!perm.granted) return;
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ['videos'], allowsMultipleSelection: false, videoMaxDuration: 120, quality: 1,
    });
    if (!result.canceled) {
      const a = result.assets[0];
      setClip({ uri: a.uri, seconds: Math.round((a.duration ?? 0) / 1000) });
    }
  };

  const send = async () => {
    if (!clip) return;
    setBusy(true);
    try {
      await api.uploadClip(clip.uri, note);
      Alert.alert('On it! 🎬', DEMO
        ? 'Demo mode: in the real app you get a notification to approve your reel in a few minutes.'
        : "You'll get a notification to approve your reel in a few minutes.");
      setClip(null); setNote('');
    } catch (e) {
      Alert.alert('Upload failed', String(e));
    } finally { setBusy(false); }
  };

  return (
    <Screen>
      <Title sub="Film it on your phone. The agent adds the hook, captions, voice-over and hashtags.">
        Turn your clip into a reel
      </Title>
      <Card onPress={pick}>
        <Body style={{ fontWeight: '800' }}>{clip ? `✅ Clip selected (${clip.seconds}s)` : '📱 Choose a video'}</Body>
        <Body muted>Your own footage, 15-60 seconds works best. Vertical or horizontal.</Body>
      </Card>
      <Label>What is it? (optional)</Label>
      <TextInput value={note} onChangeText={setNote} placeholder="e.g. vada pav at Dadar station"
        placeholderTextColor={p.sub}
        style={{ borderWidth: 1, borderColor: p.line, borderRadius: 14, padding: 14, color: p.text,
          backgroundColor: p.card, fontSize: 16 }} />
      <Button title={busy ? 'Uploading…' : 'Make my reel'} disabled={!clip || busy} onPress={send} />
      <Label>No clip today?</Label>
      <Card>
        <Body>The agent can make a realistic reel for your niche on its own.</Body>
        <Body muted style={{ marginTop: 4 }}>Uses 1 reel credit. You still approve it before it posts.</Body>
      </Card>
      <Button title="Make one for me" kind="secondary" onPress={async () => {
        await api.makeReelNow();
        Alert.alert('Started', "We'll notify you when it's ready to approve.");
      }} />
    </Screen>
  );
}
