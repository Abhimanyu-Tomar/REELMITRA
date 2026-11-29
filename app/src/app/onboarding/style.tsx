import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';

import { Body, Button, Card, Chip, Label, Screen, Steps, Title } from '@/components/ui';
import { FORMATS, LANGUAGES, PER_WEEK, type Format, type Language } from '@/lib/niches';
import { saveProfile } from '@/lib/store';

export default function Style() {
  const [language, setLanguage] = useState<Language>('Hinglish');
  const [perWeek, setPerWeek] = useState<number>(3);
  const [formats, setFormats] = useState<Format[]>(['own_clip', 'photo_motion']);
  const toggle = (f: Format) =>
    setFormats(cur => (cur.includes(f) ? cur.filter(x => x !== f) : [...cur, f]));
  return (
    <Screen>
      <Steps step={2} of={4} />
      <Title sub="You can change all of this later.">How should your reels sound?</Title>
      <Label>Language</Label>
      <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
        {LANGUAGES.map(l => <Chip key={l} title={l} selected={language === l} onPress={() => setLanguage(l)} />)}
      </View>
      <Label>Reels per week</Label>
      <View style={{ flexDirection: 'row', gap: 8 }}>
        {PER_WEEK.map(n => <Chip key={n} title={`${n}`} selected={perWeek === n} onPress={() => setPerWeek(n)} />)}
      </View>
      <Label>What kind of reels</Label>
      {FORMATS.map(f => (
        <Card key={f.id} onPress={() => toggle(f.id)} selected={formats.includes(f.id)}>
          <Body style={{ fontWeight: '800' }}>{formats.includes(f.id) ? '☑︎ ' : '☐ '}{f.label}</Body>
          <Body muted>{f.note}</Body>
        </Card>
      ))}
      <Button title="Next" disabled={!formats.length} onPress={async () => {
        await saveProfile({ language, perWeek, formats });
        router.push('/onboarding/connect');
      }} />
    </Screen>
  );
}
