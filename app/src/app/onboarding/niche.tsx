import { router } from 'expo-router';
import { useState } from 'react';
import { Text, TextInput, View } from 'react-native';

import { Body, Button, Card, Label, Screen, Steps, Title, usePalette } from '@/components/ui';
import { NICHES, type NicheId } from '@/lib/niches';
import { saveProfile } from '@/lib/store';

export default function Niche() {
  const p = usePalette();
  const [niche, setNiche] = useState<NicheId | null>(null);
  const [topic, setTopic] = useState('');
  return (
    <Screen>
      <Steps step={1} of={4} />
      <Title sub="The agent uses a playbook made for your kind of page.">What is your page about?</Title>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        {NICHES.map(n => (
          <Card key={n.id} onPress={() => setNiche(n.id)} selected={niche === n.id}
            style={{ width: '48%', minHeight: 108 }}>
            <Text style={{ fontSize: 30 }}>{n.emoji}</Text>
            <Body style={{ fontWeight: '800', marginTop: 6 }}>{n.label}</Body>
            <Body muted style={{ fontSize: 13 }}>{n.blurb}</Body>
          </Card>
        ))}
      </View>
      <Label>In your words (optional)</Label>
      <TextInput value={topic} onChangeText={setTopic} placeholder="e.g. Mumbai street food in Hindi"
        placeholderTextColor={p.sub}
        style={{ borderWidth: 1, borderColor: p.line, borderRadius: 14, padding: 14, color: p.text,
          backgroundColor: p.card, fontSize: 16 }} />
      <Button title="Next" disabled={!niche} onPress={async () => {
        await saveProfile({ niche: niche!, topic });
        router.push('/onboarding/style');
      }} />
    </Screen>
  );
}
