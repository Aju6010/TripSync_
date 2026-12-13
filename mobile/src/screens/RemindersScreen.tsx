import React, { useEffect, useState } from 'react';
import { Linking, Platform, Pressable, ScrollView, Text } from 'react-native';
import { BFF_BASE_URL, bffClient } from '../api/bffClient';
import { Action } from './TripWorkspace';

interface Notice {
  id: number;
  title: string;
  body: string;
  link: string;
  read: boolean;
}

function notificationUrl(link: string): string | null {
  if (typeof link !== 'string' || !/^\/[a-zA-Z0-9_/#-]+$/.test(link) || link.startsWith('//') || link === '/notifications') {
    return null;
  }
  return `${BFF_BASE_URL.replace(/\/+$/, '')}${link}`;
}

export function RemindersScreen() {
  const [rows, setRows] = useState<Notice[]>([]);
  const [status, setStatus] = useState('');
  const [busy, setBusy] = useState(false);
  const projectId = process.env.EXPO_PUBLIC_EAS_PROJECT_ID;
  async function load() { setRows(await bffClient.request('/api/v1/notifications')); }
  async function act(work: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setStatus('');
    try { await work(); } catch (error) { setStatus((error as Error).message); }
    finally { setBusy(false); }
  }
  async function setPush(enabled: boolean) {
    if (!projectId) throw new Error('This mobile build has no EAS project ID. In-app reminders still work.');
    if (enabled && !(await bffClient.request<{ enabled: boolean }>('/api/v1/notifications/push/status')).enabled) {
      throw new Error('Push is not enabled on the server. In-app reminders still work.');
    }
    const notifications = await import('expo-notifications');
    if (enabled) {
      if (Platform.OS === 'android') {
        await notifications.setNotificationChannelAsync('default', { name: 'Trip reminders', importance: notifications.AndroidImportance.DEFAULT });
      }
      const previous = await notifications.getPermissionsAsync();
      if (!previous.granted && !(await notifications.requestPermissionsAsync()).granted) {
        throw new Error('Notification permission was not granted. In-app reminders still work.');
      }
    }
    const { data: token } = await notifications.getExpoPushTokenAsync({ projectId });
    await bffClient.send('/api/v1/notifications/push/device', { token }, enabled ? 'PUT' : 'DELETE');
    setStatus(enabled ? 'This device is registered for reminder push.' : 'Push registration removed for this device.');
  }
  async function openNotice(row: Notice, url: string) {
    await Linking.openURL(url);
    if (!row.read) {
      await bffClient.request(`/api/v1/notifications/${row.id}/read`, { method: 'PATCH' });
      await load();
    }
  }
  useEffect(() => { load().catch(error => setStatus(error.message)); }, []);
  return <ScrollView contentContainerStyle={{ padding: 16, gap: 10 }}>
    <Text style={{ fontSize: 21, fontWeight: '700' }}>Notifications & reminders</Text>
    <Action label="Refresh notifications" disabled={busy} onPress={() => act(load)} />
    {Platform.OS !== 'web' && <>
      <Action label="Enable push on this device" disabled={busy} onPress={() => act(() => setPush(true))} />
      <Action label="Disable push on this device" disabled={busy} onPress={() => act(() => setPush(false))} />
    </>}
    {rows.map(row => {
      const url = notificationUrl(row.link);
      const text = <>
        <Text style={{ fontWeight: row.read ? '400' : '700' }}>{row.title}</Text>
        <Text>{row.body}</Text>
      </>;
      return <React.Fragment key={row.id}>
        {url ? <Pressable accessibilityRole="link" accessibilityHint="Opens the related page in the TripSync web app"
          disabled={busy} onPress={() => act(() => openNotice(row, url))}>
          {text}
          <Text style={{ color: '#295b4b', textDecorationLine: 'underline' }}>Open in TripSync web</Text>
        </Pressable> : text}
        {!row.read && <Action label="Mark as read" disabled={busy} onPress={() => act(async () => {
          await bffClient.request(`/api/v1/notifications/${row.id}/read`, { method: 'PATCH' });
          await load();
        })} />}
      </React.Fragment>;
    })}
    {!rows.length && <Text>No notifications yet.</Text>}
    {!!status && <Text accessibilityRole="alert">{status}</Text>}
  </ScrollView>;
}
