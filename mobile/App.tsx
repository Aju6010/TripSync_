import React, { useState } from 'react';
import { SafeAreaView, ScrollView, StyleSheet, Text, TextInput, TouchableOpacity, View } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { bffClient } from './src/api/bffClient';
import { PlaceAgentsScreen } from './src/screens/PlaceAgentsScreen';
import { TripsScreen } from './src/screens/TripsScreen';
import { DiscoverScreen } from './src/screens/DiscoverScreen';
import { ObservabilityScreen } from './src/screens/ObservabilityScreen';
import { OfflineCopies, VaultScreen } from './src/screens/VaultScreen';
import { RemindersScreen } from './src/screens/RemindersScreen';
import { Action } from './src/screens/TripWorkspace';

type Tab = 'agents' | 'trips' | 'discover' | 'ops' | 'vault' | 'reminders';

export default function App() {
  const [user, setUser] = useState<{ id: number; name: string; role: string } | null>(null);
  const [tab, setTab] = useState<Tab>('agents');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [offline, setOffline] = useState(false);

  async function signIn() {
    setError('');
    try {
      const res = await bffClient.login(email.trim(), password);
      setUser(res.user);
      setPassword('');
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Unable to connect to TripSync BFF.');
    }
  }

  async function signOut() {
    let message = '';
    try {
      await bffClient.request('/api/v1/auth/logout', { method: 'POST' });
    } catch {
      message = 'Signed out on this device. The server did not confirm session revocation.';
    }
    bffClient.setToken('');
    setError(message);
    setTab('agents');
    setUser(null);
  }

  if (!user) {
    if (offline) return <SafeAreaView style={styles.shell}><ScrollView contentContainerStyle={{ padding: 20, gap: 12 }}>
      <Action label="Back to sign in" onPress={() => setOffline(false)} />
      <OfflineCopies />
    </ScrollView></SafeAreaView>;
    return (
      <SafeAreaView style={styles.authWrap}>
        <StatusBar style="dark" />
        <Text style={styles.brand}>tripsync</Text>
        <Text style={styles.tagline}>
          Sign in to access your trips and AI place recommendations.
        </Text>
        <TextInput
          style={styles.input}
          value={email}
          onChangeText={setEmail}
          placeholder="Email address"
          autoCapitalize="none"
          keyboardType="email-address"
        />
        <TextInput
          style={styles.input}
          value={password}
          onChangeText={setPassword}
          placeholder="Password"
          secureTextEntry
        />
        <TouchableOpacity style={styles.primaryBtn} onPress={signIn}>
          <Text style={styles.primaryBtnText}>Sign in</Text>
        </TouchableOpacity>
        {!!error && <Text style={styles.error}>{error}</Text>}
        <Action label="Open offline vault" onPress={() => setOffline(true)} />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.shell}>
      <StatusBar style="dark" />
      <View style={styles.header}>
        <Text style={styles.headerBrand}>TripSync</Text>
        <Text style={styles.headerUser}>{user.name}</Text>
        <Action label="Sign out" onPress={signOut} />
      </View>
      {!!error && <Text style={styles.error}>{error}</Text>}

      <View style={styles.body}>
        {tab === 'agents' && <PlaceAgentsScreen />}
        {tab === 'trips' && <TripsScreen userId={user.id} />}
        {tab === 'discover' && <DiscoverScreen />}
        {tab === 'ops' && user.role === 'admin' && <ObservabilityScreen />}
        {tab === 'vault' && <VaultScreen />}
        {tab === 'reminders' && <RemindersScreen />}
      </View>

      <View style={styles.tabBar}>
        {(
          [
            ['agents', 'AI Places'],
            ['trips', 'Trips'],
            ['discover', 'Discover'],
            ['ops', 'Ops'],
            ['vault', 'Vault'],
            ['reminders', 'Reminders'],
          ] as Array<[Tab, string]>
        ).filter(([key]) => key !== 'ops' || user.role === 'admin').map(([key, label]) => (
          <TouchableOpacity
            key={key}
            style={[styles.tabBtn, tab === key && styles.tabBtnActive]}
            onPress={() => setTab(key)}
          >
            <Text style={[styles.tabText, tab === key && styles.tabTextActive]}>{label}</Text>
          </TouchableOpacity>
        ))}
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  authWrap: { flex: 1, backgroundColor: '#f7f7f4', justifyContent: 'center', padding: 24, gap: 16 },
  brand: { fontSize: 34, fontWeight: '800', color: '#295b4b' },
  tagline: { fontSize: 15, color: '#647071', lineHeight: 22 },
  input: { backgroundColor: '#fff', borderWidth: 1, borderColor: '#cfd8d1', padding: 12, borderRadius: 8 },
  primaryBtn: { backgroundColor: '#295b4b', borderRadius: 12, paddingVertical: 14, alignItems: 'center' },
  primaryBtnText: { color: '#fff', fontWeight: '700', fontSize: 15 },
  error: { color: '#a7473e', fontSize: 13 },
  shell: { flex: 1, backgroundColor: '#f7f7f4' },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#e8eae5',
    backgroundColor: '#fcfcf9',
  },
  headerBrand: { fontSize: 18, fontWeight: '800', color: '#295b4b' },
  headerUser: { fontSize: 13, fontWeight: '600', color: '#647071' },
  body: { flex: 1 },
  tabBar: {
    flexDirection: 'row',
    borderTopWidth: 1,
    borderTopColor: '#e8eae5',
    backgroundColor: '#fcfcf9',
    paddingVertical: 8,
  },
  tabBtn: { flex: 1, alignItems: 'center', paddingVertical: 6 },
  tabBtnActive: { borderTopWidth: 2, borderTopColor: '#295b4b' },
  tabText: { fontSize: 12, color: '#647071', fontWeight: '600' },
  tabTextActive: { color: '#295b4b', fontWeight: '800' },
});
