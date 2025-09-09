import React, { useState } from 'react';
import type { Prediction } from '../api';
import { setOverride } from '../api';

type Props = { predictions: Prediction[]; onChanged?: () => void };

export default function PredictionsTable({ predictions, onChanged }: Props) {
  const [saving, setSaving] = useState<string | null>(null);

  const onOverride = async (p: Prediction) => {
    const input = prompt(`Override predicted quantity for ${p.item} on ${p.date}`, String(p.predicted_quantity));
    if (input == null) return;
    const val = Number(input);
    if (Number.isNaN(val)) return alert('Invalid number');
    try {
      setSaving(`${p.item}-${p.date}`);
      await setOverride(p.item, p.date, val);
      onChanged?.();
    } finally {
      setSaving(null);
    }
  };

  return (
    <div style={{ overflowX: 'auto' }}>
      <table style={{ borderCollapse: 'collapse', width: '100%' }}>
        <thead>
          <tr>
            <th style={{ borderBottom: '1px solid #ddd', textAlign: 'left', padding: 8 }}>Date</th>
            <th style={{ borderBottom: '1px solid #ddd', textAlign: 'left', padding: 8 }}>Item</th>
            <th style={{ borderBottom: '1px solid #ddd', textAlign: 'right', padding: 8 }}>Predicted</th>
            <th style={{ borderBottom: '1px solid #ddd', textAlign: 'right', padding: 8 }}>Recommended Stock</th>
            <th style={{ borderBottom: '1px solid #ddd', textAlign: 'left', padding: 8 }}>Actions</th>
          </tr>
        </thead>
        <tbody>
          {predictions.map((p) => (
            <tr key={`${p.item}-${p.date}`}>
              <td style={{ borderBottom: '1px solid #f0f0f0', padding: 8 }}>{p.date}</td>
              <td style={{ borderBottom: '1px solid #f0f0f0', padding: 8 }}>{p.item}</td>
              <td style={{ borderBottom: '1px solid #f0f0f0', padding: 8, textAlign: 'right' }}>{p.predicted_quantity}</td>
              <td style={{ borderBottom: '1px solid #f0f0f0', padding: 8, textAlign: 'right' }}>{p.recommended_stock}</td>
              <td style={{ borderBottom: '1px solid #f0f0f0', padding: 8 }}>
                <button onClick={() => onOverride(p)} disabled={saving === `${p.item}-${p.date}`}>
                  {saving === `${p.item}-${p.date}` ? 'Saving...' : 'Override'}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}


