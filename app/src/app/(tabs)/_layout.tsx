import { Tabs } from 'expo-router';
import { Text } from 'react-native';

import { Brand, usePalette } from '@/components/ui';

function icon(emoji: string) {
  return function TabIcon() {
    return <Text style={{ fontSize: 20 }}>{emoji}</Text>;
  };
}

export default function TabsLayout() {
  const p = usePalette();
  return (
    <Tabs screenOptions={{
      headerShown: false,
      tabBarActiveTintColor: Brand.saffron,
      tabBarStyle: { backgroundColor: p.card, borderTopColor: p.line },
    }}>
      <Tabs.Screen name="index" options={{ title: 'Home', tabBarIcon: icon('🏠') }} />
      <Tabs.Screen name="create" options={{ title: 'Create', tabBarIcon: icon('🎬') }} />
      <Tabs.Screen name="settings" options={{ title: 'Settings', tabBarIcon: icon('⚙️') }} />
    </Tabs>
  );
}
