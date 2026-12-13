import React, { useState } from 'react';
import {
  ActivityIndicator,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from 'react-native';
import { bffClient, PlaceRecommendationResponse } from '../api/bffClient';

const SAMPLE_PROMPTS = [
  'Find a private pool villa in Munnar for 6 people under ₹8,000 per night',
  'Suggest a 3-day trip in January for two people interested in tea and hiking',
  'Recommend nature and coffee places in Coorg for 4 friends in November',
];

export function PlaceAgentsScreen() {
  const [message, setMessage] = useState(SAMPLE_PROMPTS[0]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<PlaceRecommendationResponse | null>(null);

  async function runAgents() {
    if (!message.trim()) return;
    setLoading(true);
    setError('');
    try {
      const res = await bffClient.runPlaceAgents(message.trim());
      setResult(res);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Unable to reach AI Place Agents.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.kicker}>5-AGENT ORCHESTRATOR</Text>
      <Text style={styles.heading}>AI Place Recommendations</Text>
      <Text style={styles.sub}>
        IntentParser · PlaceDiscovery · GroupFitScoring · ItineraryPlanner · GroundedCritic
      </Text>

      <View style={styles.chips}>
        {SAMPLE_PROMPTS.map((p) => (
          <TouchableOpacity key={p} style={styles.chip} onPress={() => setMessage(p)}>
            <Text style={styles.chipText} numberOfLines={1}>{p}</Text>
          </TouchableOpacity>
        ))}
      </View>

      <TextInput
        style={styles.input}
        value={message}
        onChangeText={setMessage}
        multiline
        placeholder="Describe destination, group size, budget, and interests..."
      />

      <TouchableOpacity style={styles.button} onPress={runAgents} disabled={loading}>
        {loading ? (
          <ActivityIndicator color="#fff" />
        ) : (
          <Text style={styles.buttonText}>Run AI Place Agents</Text>
        )}
      </TouchableOpacity>

      {!!error && <Text style={styles.error}>{error}</Text>}

      {result && (
        <View style={styles.section}>
          <View style={styles.metaRow}>
            <Text style={styles.badge}>Run {result.run_id}</Text>
            <Text style={styles.badge}>
              {result.cache_hit ? 'Cache HIT' : 'Cache MISS'} ({result.cache_backend})
            </Text>
          </View>

          <View style={styles.card}>
            <Text style={styles.cardTitle}>Grounded Summary ({result.provider})</Text>
            <Text style={styles.body}>{result.explanation}</Text>
          </View>

          <Text style={styles.sectionTitle}>Agent Pipeline Execution</Text>
          {result.agent_traces.map((t, i) => (
            <View key={t.agent} style={styles.card}>
              <Text style={styles.cardTitle}>
                0{i + 1}. {t.agent} · {t.duration_ms} ms
              </Text>
              <Text style={styles.muted}>{t.role}</Text>
              <Text style={styles.body}>{t.summary}</Text>
            </View>
          ))}

          <Text style={styles.sectionTitle}>Top Scored Place Matches</Text>
          {result.recommendations.slice(0, 6).map((item) => (
            <View key={item.recommendation_id} style={styles.card}>
              <View style={styles.metaRow}>
                <Text style={styles.cardTitle}>{item.name}</Text>
                {item.match_score ? <Text style={styles.score}>{item.match_score}/100</Text> : null}
              </View>
              <Text style={styles.muted}>
                {item.recommendation_type} · {item.destination || item.state || 'India'}
              </Text>
              <Text style={styles.body}>{(item.match_reasons || []).join(' · ')}</Text>
            </View>
          ))}

          {result.day_plan.length > 0 && (
            <>
              <Text style={styles.sectionTitle}>Synthesized Day-by-Day Plan</Text>
              {result.day_plan.map((d) => (
                <View key={d.day} style={styles.card}>
                  <Text style={styles.cardTitle}>Day {d.day} · Base: {d.base_stay}</Text>
                  {d.stops.map((s) => (
                    <Text key={`${d.day}-${s.slot}`} style={styles.body}>
                      • {s.slot} ({s.recommended_window}): {s.place_name} ({s.match_score}/100)
                    </Text>
                  ))}
                </View>
              ))}
            </>
          )}
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f7f7f4' },
  content: { padding: 16, paddingBottom: 40 },
  kicker: { fontSize: 10, fontWeight: '700', letterSpacing: 1.4, color: '#36745e' },
  heading: { fontSize: 22, fontWeight: '800', color: '#1d282a', marginTop: 4 },
  sub: { fontSize: 12, color: '#647071', marginTop: 4, marginBottom: 12 },
  chips: { gap: 6, marginBottom: 10 },
  chip: { backgroundColor: '#eaf1eb', paddingHorizontal: 10, paddingVertical: 6, borderRadius: 14 },
  chipText: { fontSize: 12, color: '#295b4b', fontWeight: '600' },
  input: {
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#e8eae5',
    borderRadius: 10,
    padding: 12,
    minHeight: 74,
    textAlignVertical: 'top',
    color: '#1d282a',
  },
  button: {
    backgroundColor: '#295b4b',
    borderRadius: 10,
    paddingVertical: 13,
    alignItems: 'center',
    marginTop: 10,
  },
  buttonText: { color: '#fff', fontWeight: '700', fontSize: 14 },
  error: { color: '#a7473e', marginTop: 10, fontSize: 13 },
  section: { marginTop: 16, gap: 10 },
  sectionTitle: { fontSize: 15, fontWeight: '700', color: '#1d282a', marginTop: 6 },
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 13,
    borderWidth: 1,
    borderColor: '#e8eae5',
    gap: 4,
  },
  cardTitle: { fontSize: 14, fontWeight: '700', color: '#1d282a' },
  muted: { fontSize: 12, color: '#647071' },
  body: { fontSize: 13, color: '#1d282a', lineHeight: 19 },
  metaRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  badge: {
    backgroundColor: '#edf3f6',
    color: '#527893',
    fontSize: 11,
    fontWeight: '700',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 8,
  },
  score: {
    backgroundColor: '#eaf1eb',
    color: '#295b4b',
    fontSize: 12,
    fontWeight: '700',
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 8,
  },
});
