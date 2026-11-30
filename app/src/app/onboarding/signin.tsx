import { router } from 'expo-router';
import { useState } from 'react';
import { Alert, TextInput } from 'react-native';

import { Body, Button, Screen, Title, usePalette } from '@/components/ui';
import { supabase } from '@/lib/supabase';

export default function SignIn() {
  const p = usePalette();
  const [email, setEmail] = useState('');
  const [code, setCode] = useState('');
  const [sent, setSent] = useState(false);
  const [busy, setBusy] = useState(false);
  const input = { borderWidth: 1, borderColor: p.line, borderRadius: 14, padding: 14, color: p.text,
    backgroundColor: p.card, fontSize: 18 } as const;

  const send = async () => {
    if (!supabase) return router.push('/onboarding/niche');
    setBusy(true);
    const { error } = await supabase.auth.signInWithOtp({ email: email.trim() });
    setBusy(false);
    if (error) Alert.alert('Could not send the code', error.message);
    else setSent(true);
  };

  const verify = async () => {
    if (!supabase) return;
    setBusy(true);
    const { error } = await supabase.auth.verifyOtp({ email: email.trim(), token: code.trim(), type: 'email' });
    setBusy(false);
    if (error) Alert.alert('Wrong or expired code', error.message);
    else router.replace('/onboarding/niche');
  };

  return (
    <Screen>
      <Title sub={sent ? `We sent a 6-digit code to ${email}.` : 'We email you a code. No password to remember.'}>
        {sent ? 'Enter the code' : 'Sign in'}
      </Title>
      {!sent ? (
        <>
          <TextInput value={email} onChangeText={setEmail} placeholder="you@email.com" placeholderTextColor={p.sub}
            keyboardType="email-address" autoCapitalize="none" autoComplete="email" style={input} />
          <Button title={busy ? 'Sending…' : 'Send code'} disabled={busy || !email.includes('@')} onPress={send} />
          {!supabase ? <Body muted style={{ textAlign: 'center' }}>Demo mode: sign-in is skipped.</Body> : null}
        </>
      ) : (
        <>
          <TextInput value={code} onChangeText={setCode} placeholder="123456" placeholderTextColor={p.sub}
            keyboardType="number-pad" maxLength={6} autoComplete="one-time-code" style={input} />
          <Button title={busy ? 'Checking…' : 'Continue'} disabled={busy || code.length < 6} onPress={verify} />
          <Button title="Use a different email" kind="secondary" onPress={() => { setSent(false); setCode(''); }} />
        </>
      )}
    </Screen>
  );
}
