import React, { useEffect, useState } from 'react';
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { bffClient } from '../api/bffClient';
import { Action, TripWorkspace } from './TripWorkspace';

interface TripSummary {
  id: number;
  name: string;
  destination: string;
  status: string;
  budget_pp: number;
  workspace_access: boolean;
  my_interest: string | null;
}

export function TripsScreen({ userId }: { userId: number }) {
  const [trips, setTrips] = useState<TripSummary[]>([]);
  const [error, setError] = useState('');
  const [selected, setSelected] = useState<number>();

  async function loadTrips() {
    setError('');
    try {
      const data = await bffClient.graphql<{ trips: TripSummary[] }>(
        'query { trips { id name destination status budget_pp workspace_access my_interest } }'
      );
      setTrips(data.trips || []);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Failed to load trips via GraphQL BFF.');
    }
  }

  useEffect(() => {
    loadTrips();
  }, []);

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.row}>
        <View>
          <Text style={styles.kicker}>GRAPHQL + REST BFF</Text>
          <Text style={styles.heading}>Shared Trips</Text>
        </View>
        <TouchableOpacity style={styles.refreshBtn} onPress={loadTrips}>
          <Text style={styles.refreshText}>Refresh</Text>
        </TouchableOpacity>
      </View>

      {!!error && <Text style={styles.error}>{error}</Text>}

      {trips.map((t) => (
        <View key={t.id} style={styles.card}>
          <View style={styles.row}>
            <Text style={styles.title}>{t.name}</Text>
            <Text style={styles.badge}>{t.status}</Text>
          </View>
          <Text style={styles.sub}>
            {t.destination || 'Destination open'} · ₹{t.budget_pp}/person
          </Text>
          {t.workspace_access ? <>
            <Action label={selected===t.id?'Close workspace':'Open itinerary and expenses'} onPress={() => setSelected(selected===t.id?undefined:t.id)} />
            {selected===t.id && <TripWorkspace tripId={t.id} userId={userId} />}
          </> : <Text style={styles.sub}>Use the organiser’s invitation link in the web app to join.</Text>}
        </View>
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f7f7f4' },
  content: { padding: 16, gap: 10 },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  kicker: { fontSize: 10, fontWeight: '700', letterSpacing: 1.4, color: '#36745e' },
  heading: { fontSize: 22, fontWeight: '800', color: '#1d282a', marginTop: 4 },
  refreshBtn: { backgroundColor: '#eaf1eb', paddingHorizontal: 12, paddingVertical: 8, borderRadius: 8 },
  refreshText: { color: '#295b4b', fontWeight: '700', fontSize: 12 },
  card: { backgroundColor: '#fff', borderRadius: 12, padding: 14, borderWidth: 1, borderColor: '#e8eae5', gap: 4 },
  title: { fontSize: 15, fontWeight: '700', color: '#1d282a' },
  sub: { fontSize: 13, color: '#647071' },
  badge: { backgroundColor: '#eaf1eb', color: '#295b4b', paddingHorizontal: 8, paddingVertical: 2, borderRadius: 8, fontSize: 11, fontWeight: '700' },
  error: { color: '#a7473e', fontSize: 13 },
});
