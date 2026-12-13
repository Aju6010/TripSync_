import React, { useEffect, useState } from 'react';
import { Linking, Platform, ScrollView, Text } from 'react-native';
import * as DocumentPicker from 'expo-document-picker';
import { BFF_BASE_URL, bffClient } from '../api/bffClient';
import { downloadDocument, forgetOffline, listOffline, openOffline, saveOffline } from '../api/vault';
import { Action, Field } from './TripWorkspace';

export function OfflineCopies() {
  const [files, setFiles] = useState<string[]>([]);
  const [selection, select] = useState('');
  const [passphrase, setPassphrase] = useState('');
  const [status, setStatus] = useState('');
  const [busy, setBusy] = useState(false);
  async function reload() { setFiles(await listOffline()); }
  useEffect(() => { if (Platform.OS !== 'web') reload().catch(error => setStatus(error.message)); }, []);

  async function act(work: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setStatus('');
    try { await work(); } catch (error) { setStatus((error as Error).message); }
    finally { setBusy(false); setPassphrase(''); }
  }

  if (Platform.OS === 'web') return <Action label="Open browser offline vault" onPress={() => { Linking.openURL(`${BFF_BASE_URL}/offline.html`).catch(error => setStatus(error.message)); }} />;
  return <>
    <Text>Encrypted offline copies on this device: {files.length}</Text>
    {files.map(file => <Action key={file} label={`Select encrypted copy ${file.slice(0, 6)}`} onPress={() => { select(file); setPassphrase(''); }} />)}
    {selection !== '' && <>
      <Text>Selected copy {selection.slice(0, 6)}</Text>
      <Field label="Offline copy passphrase" value={passphrase} set={setPassphrase} secure />
      <Action label="Unlock and open share sheet" disabled={busy || !passphrase} onPress={() => act(() => openOffline(selection, passphrase))} />
      <Action label="Forget selected offline copy" disabled={busy} onPress={() => act(async () => { await forgetOffline(selection); select(''); await reload(); })} />
    </>}
    {!!status && <Text accessibilityRole="alert">{status}</Text>}
  </>;
}

interface DocumentInfo {
  id: number;
  filename: string;
  shared_with_trip: boolean;
  trip_name?: string;
  can_delete: boolean;
}

export function VaultScreen() {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [trips, setTrips] = useState<{ id: number; name: string }[]>([]);
  const [tripId, setTripId] = useState<number>();
  const [target, setTarget] = useState<DocumentInfo>();
  const [asset, setAsset] = useState<DocumentPicker.DocumentPickerAsset>();
  const [passphrase, setPassphrase] = useState('');
  const [confirmation, setConfirmation] = useState('');
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState('');
  const [revision, setRevision] = useState(0);

  async function load() {
    const [docs, tripList] = await Promise.all([
      bffClient.request<DocumentInfo[]>('/api/v1/documents'),
      bffClient.request<{ id: number; name: string }[]>('/api/v1/trips'),
    ]);
    setDocuments(docs);
    setTrips(tripList);
  }
  useEffect(() => { load().catch(error => setStatus(error.message)); }, []);

  async function act(work: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setStatus('');
    try { await work(); } catch (error) { setStatus((error as Error).message); }
    finally { setBusy(false); }
  }

  return <ScrollView contentContainerStyle={{ padding: 16, gap: 10 }} keyboardShouldPersistTaps="handled">
    <Text style={{ fontSize: 21, fontWeight: '700' }}>Trip document vault</Text>
    <Action label="Refresh documents" disabled={busy} onPress={() => act(load)} />
    {documents.map(doc => <React.Fragment key={doc.id}>
      <Text>{doc.filename} · {doc.shared_with_trip ? `Shared with ${doc.trip_name || 'trip'}` : 'Private'}</Text>
      <Action label={`Download ${doc.filename}`} disabled={busy} onPress={() => act(() => downloadDocument(doc.id, doc.filename))} />
      {Platform.OS !== 'web' && <Action label={`Save ${doc.filename} encrypted offline`} onPress={() => { setTarget(doc); setPassphrase(''); setConfirmation(''); }} />}
      {doc.can_delete && <Action label={`Delete ${doc.filename} from server`} disabled={busy} onPress={() => {
        act(async () => {
          await bffClient.request(`/api/v1/documents/${doc.id}`, { method: 'DELETE' });
          if (target?.id === doc.id) setTarget(undefined);
          setStatus('Server copy deleted. Previously downloaded copies are unaffected.');
          await load();
        });
      }} />}
    </React.Fragment>)}
    {target && <>
      <Text>Save {target.filename}. Use a unique passphrase. TripSync cannot recover it.</Text>
      <Field label="New passphrase" value={passphrase} set={setPassphrase} secure />
      <Field label="Confirm passphrase" value={confirmation} set={setConfirmation} secure />
      <Action disabled={busy || passphrase.length < 12 || passphrase !== confirmation} label="Save encrypted copy" onPress={() => act(async () => {
        try { await saveOffline(target.id, passphrase); } finally { setPassphrase(''); setConfirmation(''); }
        setTarget(undefined);
        setRevision(value => value + 1);
        setStatus('Saved encrypted copy on this device.');
      })} />
    </>}
    <OfflineCopies key={revision} />
    <Text>Personal files are private by default. Only share with participating trip members if you have permission from everyone whose data is in the file.</Text>
    <Action label={tripId === undefined ? 'Private upload selected' : 'Choose private upload'} onPress={() => setTripId(undefined)} />
    {trips.map(trip => <Action key={trip.id} label={`${tripId === trip.id ? '✓ ' : ''}Share with ${trip.name}`} onPress={() => setTripId(trip.id)} />)}
    <Action label="Choose a PDF or image" disabled={busy} onPress={() => act(async () => {
      const picked = await DocumentPicker.getDocumentAsync({ type: ['application/pdf', 'image/jpeg', 'image/png', 'image/webp'], copyToCacheDirectory: false });
      if (!picked.canceled) setAsset(picked.assets[0]);
    })} />
    {asset && <Action label={`${tripId === undefined ? 'Upload privately' : 'Confirm share and upload'}: ${asset.name}`} disabled={busy} onPress={() => act(async () => {
      const data = new FormData();
      const file = asset.file ?? ({ uri: asset.uri, name: asset.name, type: asset.mimeType || 'application/octet-stream' }) as unknown as Blob;
      data.append('file', file);
      if (tripId !== undefined) data.append('confirm_shared', 'true');
      await bffClient.request(`/api/v1/documents${tripId === undefined ? '' : `?trip_id=${tripId}`}`, { method: 'POST', body: data });
      setAsset(undefined);
      await load();
    })} />}
    {!!status && <Text accessibilityRole="alert">{status}</Text>}
  </ScrollView>;
}
