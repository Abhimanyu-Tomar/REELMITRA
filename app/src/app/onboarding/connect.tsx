import * as Linking from 'expo-linking';
import { router } from 'expo-router';
import * as WebBrowser from 'expo-web-browser';
import { useState } from 'react';
import { Alert, Text, View } from 'react-native';

import { Body, Button, Card, Screen, Steps, Title } from '@/components/ui';
import { api, DEMO } from '@/lib/api';
import { saveProfile } from '@/lib/store';

export default function Connect() {
  const [busy, setBusy] = useState(false);
  const connect = async () => {
    setBusy(true);
    try {
      const returnTo = Linking.createURL('connected');
      const url = await api.instagramConnectUrl(returnTo);
      let username = 'your.page';
      if (url && !DEMO) {
        const result = await WebBrowser.openAuthSessionAsync(url, returnTo);
        if (result.type !== 'success') return;
        const back = new URL(result.url).searchParams;
        if (back.get('error')) throw new Error(back.get('error')!);
        username = back.get('username') ?? username;
      }
      await saveProfile({ instagram: username });
      router.push('/onboarding/plan');
    } catch (e) {
      Alert.alert('Could not connect', String(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <Screen>
      <Steps step={3} of={4} />
      <Title sub="Log in with Instagram. We never see your password.">Connect your Instagram</Title>
      <Card>
        <Body style={{ fontWeight: '800', marginBottom: 6 }}>You need a professional account</Body>
        <Body muted>Instagram → Settings → Account type and tools → Switch to professional (Creator or Business). It&apos;s free and takes 30 seconds.</Body>
      </Card>
      <Card>
        <Body style={{ fontWeight: '800', marginBottom: 8 }}>The agent will be able to</Body>
        {['Post reels you approve', 'Reply to comments and DMs', 'Read your insights to learn what works']
          .map(t => <View key={t} style={{ flexDirection: 'row', gap: 8 }}><Text>✓</Text><Body>{t}</Body></View>)}
        <Body muted style={{ marginTop: 8 }}>It never sends cold DMs, follows or likes on your behalf.</Body>
      </Card>
      <Button title={busy ? 'Connecting…' : 'Continue with Instagram'} disabled={busy} onPress={connect} />
      {DEMO ? <Body muted style={{ textAlign: 'center' }}>Demo mode: no real account is connected.</Body> : null}
    </Screen>
  );
}
