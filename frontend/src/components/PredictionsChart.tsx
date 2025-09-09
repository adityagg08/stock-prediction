import React from 'react';
import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, CartesianGrid } from 'recharts';
import type { Prediction } from '../api';

type Props = { predictions: Prediction[] };

export default function PredictionsChart({ predictions }: Props) {
  const data = predictions.map((p) => ({
    date: p.date,
    predicted: p.predicted_quantity,
    stock: p.recommended_stock,
    item: p.item,
  }));

  return (
    <div style={{ width: '100%', height: 320 }}>
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 16, right: 24, left: 8, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="predicted" stroke="#8884d8" name="Predicted" dot={false} />
          <Line type="monotone" dataKey="stock" stroke="#82ca9d" name="Recommended Stock" dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}


