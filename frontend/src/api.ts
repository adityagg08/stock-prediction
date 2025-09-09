import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

export const api = axios.create({
  baseURL: API_URL,
});

export type Prediction = {
  date: string;
  item: string;
  predicted_quantity: number;
  recommended_stock: number;
};

export async function uploadSales(file: File): Promise<{ status: string; rows?: number; message?: string }>{
  const form = new FormData();
  form.append('file', file);
  const { data } = await api.post('/upload', form, { headers: { 'Content-Type': 'multipart/form-data' } });
  return data;
}

export async function getWeeklyPredictions(bufferPercent: number): Promise<Prediction[]>{
  const { data } = await api.get('/predictions/week', { params: { buffer_percent: bufferPercent } });
  return data.predictions as Prediction[];
}

export async function listItems(): Promise<string[]>{
  const { data } = await api.get('/items');
  return data as string[];
}

export async function setOverride(item: string, date: string, predictedQuantity: number): Promise<void>{
  await api.post('/overrides', { item, date, predicted_quantity: predictedQuantity });
}



