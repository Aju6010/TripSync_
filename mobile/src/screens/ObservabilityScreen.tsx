import React, { useEffect, useState } from 'react';
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { bffClient } from '../api/bffClient';

interface ObsSummary {
  requests: { total: number; errors_5xx: number; p95_ms: number };
  cache: { backend: string; hits: number; misses: number; hit_rate_pct: number };
  nosql: { backend: string; total_documents: number };
  events: { backend: string; published_total: number };
  alerts: Array<{ id: string; severity: string; status: string; message: string }>;
}

export function ObservabilityScreen() {
  const [data, setData] = useState<ObsSummary | null>(null);

  async function load() {
    try {
      setData(await bffClient.request<ObsSummary>('/api/v1/system/observability'));
    } catch {
      setData(null);
    }
  }

  useEffect(() => {
    load();
  }, []);

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.row}>
        <View>
          <Text style={styles.kicker}>SRE & POLYGLOT TELEMETRY</Text>
          <Text style={styles.heading}>System Observability</Text>
        </View>
        <TouchableOpacity style={styles.btn} onPress={load}>
          <Text style={styles.btnText}>Refresh</Text>
        </TouchableOpacity>
      </View>

      {data && (
        <>
          <View style={styles.card}>
            <Text style={styles.title}>BFF Requests & Latency</Text>
            <Text style={styles.sub}>
              Total: {data.requests.total} · 5xx: {data.requests.errors_5xx} · p95: {data.requests.p95_ms} ms
            </Text>
          </View>
          <View style={styles.card}>
            <Text style={styles.title}>Cache ({data.cache.backend})</Text>
            <Text style={styles.sub}>
              Hit Rate: {data.cache.hit_rate_pct}% ({data.cache.hits} hits / {data.cache.misses} misses)
            </Text>
          </View>
          <View style={styles.card}>
            <Text style={styles.title}>Polyglot NoSQL ({data.nosql.backend})</Text>
            <Text style={styles.sub}>Stored Documents: {data.nosql.total_documents}</Text>
          </View>
          <View style={styles.card}>
            <Text style={styles.title}>CDC Event Stream ({data.events.backend})</Text>
            <Text style={styles.sub}>Published Events: {data.events.published_total}</Text>
          </View>
          {data.alerts.map((a) => (
            <View key={a.id} style={styles.card}>
              <Text style={styles.title}>{a.id} ({a.severity})</Text>
              <Text style={styles.sub}>{a.message}</Text>
            </View>
          ))}
        </>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f7f7f4' },
  content: { padding: 16, gap: 10 },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  kicker: { fontSize: 10, fontWeight: '700', letterSpacing: 1.4, color: '#36745e' },
  heading: { fontSize: 22, fontWeight: '800', color: '#1d282a', marginTop: 4 },
  btn: { backgroundColor: '#eaf1eb', paddingHorizontal: 12, paddingVertical: 8, borderRadius: 8 },
  btnText: { color: '#295b4b', fontWeight: '700', fontSize: 12 },
  card: { backgroundColor: '#fff', borderRadius: 12, padding: 14, borderWidth: 1, borderColor: '#e8eae5', gap: 4 },
  title: { fontSize: 15, fontWeight: '700', color: '#1d282a' },
  sub: { fontSize: 13, color: '#647071' },
});
