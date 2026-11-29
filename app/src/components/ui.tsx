import type { ReactNode } from 'react';
import {
  Pressable, ScrollView, StyleSheet, Text, View, useColorScheme, type ViewStyle,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

export const Brand = { saffron: '#FF6B2C', saffronDark: '#E0541A', green: '#1E9E5A', red: '#D93B3B' };

export function usePalette() {
  const dark = useColorScheme() === 'dark';
  return dark
    ? { bg: '#0E0E10', card: '#1B1B1F', text: '#F5F5F7', sub: '#A8A8B3', line: '#2C2C33', chip: '#26262C' }
    : { bg: '#FAF8F5', card: '#FFFFFF', text: '#17171A', sub: '#6B6B76', line: '#ECE8E2', chip: '#F2EEE8' };
}

export function Screen({ children, scroll = true }: { children: ReactNode; scroll?: boolean }) {
  const p = usePalette();
  const body = <View style={styles.inner}>{children}</View>;
  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: p.bg }}>
      {scroll ? <ScrollView contentContainerStyle={{ paddingBottom: 48 }}>{body}</ScrollView> : body}
    </SafeAreaView>
  );
}

export function Title({ children, sub }: { children: ReactNode; sub?: ReactNode }) {
  const p = usePalette();
  return (
    <View style={{ marginBottom: 20 }}>
      <Text style={[styles.title, { color: p.text }]}>{children}</Text>
      {sub ? <Text style={[styles.sub, { color: p.sub }]}>{sub}</Text> : null}
    </View>
  );
}

export function Label({ children }: { children: ReactNode }) {
  const p = usePalette();
  return <Text style={[styles.label, { color: p.sub }]}>{children}</Text>;
}

export function Body({ children, muted, style }: { children: ReactNode; muted?: boolean; style?: object }) {
  const p = usePalette();
  return <Text style={[styles.body, { color: muted ? p.sub : p.text }, style]}>{children}</Text>;
}

export function Card({ children, style, onPress, selected }: {
  children: ReactNode; style?: ViewStyle; onPress?: () => void; selected?: boolean;
}) {
  const p = usePalette();
  const cardStyle = [styles.card, { backgroundColor: p.card, borderColor: selected ? Brand.saffron : p.line,
    borderWidth: selected ? 2 : 1 }, style];
  return onPress
    ? <Pressable onPress={onPress} style={({ pressed }) => [cardStyle, pressed && { opacity: 0.85 }]}>{children}</Pressable>
    : <View style={cardStyle}>{children}</View>;
}

export function Button({ title, onPress, kind = 'primary', disabled }: {
  title: string; onPress: () => void; kind?: 'primary' | 'secondary' | 'danger'; disabled?: boolean;
}) {
  const p = usePalette();
  const bg = kind === 'primary' ? Brand.saffron : kind === 'danger' ? 'transparent' : p.chip;
  const fg = kind === 'primary' ? '#fff' : kind === 'danger' ? Brand.red : p.text;
  return (
    <Pressable disabled={disabled} onPress={onPress}
      style={({ pressed }) => [styles.button, { backgroundColor: bg, opacity: disabled ? 0.4 : pressed ? 0.85 : 1,
        borderWidth: kind === 'danger' ? 1 : 0, borderColor: Brand.red }]}>
      <Text style={[styles.buttonText, { color: fg }]}>{title}</Text>
    </Pressable>
  );
}

export function Chip({ title, selected, onPress }: { title: string; selected?: boolean; onPress: () => void }) {
  const p = usePalette();
  return (
    <Pressable onPress={onPress}
      style={[styles.chip, { backgroundColor: selected ? Brand.saffron : p.chip }]}>
      <Text style={{ color: selected ? '#fff' : p.text, fontWeight: '600' }}>{title}</Text>
    </Pressable>
  );
}

export function Stat({ value, label }: { value: string; label: string }) {
  const p = usePalette();
  return (
    <View style={[styles.stat, { backgroundColor: p.card, borderColor: p.line }]}>
      <Text style={[styles.statValue, { color: p.text }]}>{value}</Text>
      <Text style={{ color: p.sub, fontSize: 13 }}>{label}</Text>
    </View>
  );
}

export function Steps({ step, of }: { step: number; of: number }) {
  const p = usePalette();
  return (
    <View style={{ flexDirection: 'row', gap: 6, marginBottom: 18 }}>
      {Array.from({ length: of }, (_, i) => (
        <View key={i} style={{ flex: 1, height: 4, borderRadius: 2,
          backgroundColor: i < step ? Brand.saffron : p.line }} />
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  inner: { paddingHorizontal: 20, paddingTop: 12, gap: 12 },
  title: { fontSize: 28, fontWeight: '800', letterSpacing: -0.5 },
  sub: { fontSize: 16, marginTop: 6, lineHeight: 22 },
  label: { fontSize: 13, fontWeight: '700', textTransform: 'uppercase', letterSpacing: 0.8, marginTop: 8 },
  body: { fontSize: 15, lineHeight: 21 },
  card: { borderRadius: 16, padding: 16 },
  button: { borderRadius: 14, paddingVertical: 15, alignItems: 'center' },
  buttonText: { fontSize: 16, fontWeight: '700' },
  chip: { borderRadius: 999, paddingHorizontal: 16, paddingVertical: 10 },
  stat: { flex: 1, borderRadius: 16, borderWidth: 1, padding: 14 },
  statValue: { fontSize: 22, fontWeight: '800' },
});
