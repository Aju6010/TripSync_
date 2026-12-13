import React, { useEffect, useState } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { bffClient } from '../api/bffClient';

interface DestinationItem {
  slug: string;
  name: string;
  state: string;
  category: string;
  best_season: string;
  budget_range: string;
}

export function DiscoverScreen() {
  const [places, setPlaces] = useState<DestinationItem[]>([]);

  useEffect(() => {
    bffClient
      .request<DestinationItem[]>('/api/v1/destinations')
      .then(setPlaces)
      .catch(() => setPlaces([]));
  }, []);

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.kicker}>CACHED CATALOGUE</Text>
      <Text style={styles.heading}>Discover Places</Text>
      {places.map((p) => (
        <View key={p.slug} style={styles.card}>
          <Text style={styles.title}>
            {p.name}, {p.state}
          </Text>
          <Text style={styles.sub}>
            {p.category} · Best: {p.best_season}
          </Text>
          <Text style={styles.sub}>Indicative range: {p.budget_range}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f7f7f4' },
  content: { padding: 16, gap: 10 },
  kicker: { fontSize: 10, fontWeight: '700', letterSpacing: 1.4, color: '#36745e' },
  heading: { fontSize: 22, fontWeight: '800', color: '#1d282a', marginTop: 4 },
  card: { backgroundColor: '#fff', borderRadius: 12, padding: 14, borderWidth: 1, borderColor: '#e8eae5', gap: 4 },
  title: { fontSize: 15, fontWeight: '700', color: '#1d282a' },
  sub: { fontSize: 13, color: '#647071' },
});
