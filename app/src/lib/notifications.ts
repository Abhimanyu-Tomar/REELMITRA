import Constants from 'expo-constants';
import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';

import { api } from './api';

// Each new reel arrives as a notification with Approve / Reject buttons.
export const APPROVAL_CATEGORY = 'reelapproval';

Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowBanner: true, shouldShowList: true, shouldPlaySound: true, shouldSetBadge: true,
  }),
});

export async function setUpNotifications(): Promise<string | null> {
  if (Platform.OS === 'web') return null;
  if (Platform.OS === 'android') {
    await Notifications.setNotificationChannelAsync('default', {
      // eslint-disable-next-line import/namespace -- re-exported enum the import plugin can't follow
      name: 'Reels to approve', importance: Notifications.AndroidImportance.MAX,
    });
  }
  await Notifications.setNotificationCategoryAsync(APPROVAL_CATEGORY, [
    { identifier: 'approve', buttonTitle: 'Approve ✅' },
    { identifier: 'reject', buttonTitle: 'Reject', options: { isDestructive: true } },
  ]);
  const perm = await Notifications.getPermissionsAsync();
  if (!perm.granted && !(await Notifications.requestPermissionsAsync()).granted) return null;
  const projectId = Constants.expoConfig?.extra?.eas?.projectId ?? Constants.easConfig?.projectId;
  if (!projectId) return null; // set after `eas init`
  const token = (await Notifications.getExpoPushTokenAsync({ projectId })).data;
  await api.registerPush(token);
  return token;
}

/** Approve or reject straight from the notification's buttons. */
export function listenForDecisions(onOpen: (reelId: string) => void): () => void {
  const sub = Notifications.addNotificationResponseReceivedListener(async res => {
    const reelId = res.notification.request.content.data?.reelId as string | undefined;
    if (!reelId) return;
    if (res.actionIdentifier === 'approve') await api.decide(reelId, 'approve');
    else if (res.actionIdentifier === 'reject') await api.decide(reelId, 'reject');
    else onOpen(reelId);
  });
  return () => sub.remove();
}
