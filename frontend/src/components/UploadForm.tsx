import React, { useState } from 'react';
import { uploadSales } from '../api';

type Props = { onUploaded?: () => void };

export default function UploadForm({ onUploaded }: Props) {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setLoading(true);
    setMessage(null);
    try {
      const res = await uploadSales(file);
      setMessage(res.message || `Uploaded ${res.rows ?? 0} rows`);
      onUploaded?.();
    } catch (err: any) {
      setMessage(err?.response?.data?.message || 'Upload failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={onSubmit} style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
      <input type="file" accept=".csv,.xlsx,.xls" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
      <button type="submit" disabled={!file || loading}>
        {loading ? 'Uploading...' : 'Upload Sales'}
      </button>
      {message && <span>{message}</span>}
    </form>
  );
}



