import { useEffect, useState } from 'react'
import './App.css'
import UploadForm from './components/UploadForm'
import PredictionsTable from './components/PredictionsTable'
import PredictionsChart from './components/PredictionsChart'
import { getWeeklyPredictions } from './api'
import type { Prediction } from './api'

function App() {
  const [buffer, setBuffer] = useState<number>(10)
  const [predictions, setPredictions] = useState<Prediction[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const load = async () => {
    setLoading(true)
    try {
      setError(null)
      const preds = await getWeeklyPredictions(buffer)
      setPredictions(preds)
    } catch (e: any) {
      setError('Could not load predictions. Is the API running?')
      setPredictions([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: 16 }}>
      <h2>Stock Requirement Predictor</h2>
      <div style={{ display: 'flex', gap: 16, alignItems: 'center', flexWrap: 'wrap' }}>
        <UploadForm onUploaded={load} />
        <label>
          Buffer %
          <input
            type="number"
            value={buffer}
            onChange={(e) => setBuffer(Number(e.target.value))}
            style={{ marginLeft: 8, width: 80 }}
          />
        </label>
        <button onClick={load} disabled={loading}>{loading ? 'Loading...' : 'Refresh Predictions'}</button>
      </div>

      {error && (
        <div style={{ marginTop: 12, color: '#ff6b6b' }}>{error}</div>
      )}
      <div style={{ marginTop: 24 }}>
        <PredictionsChart predictions={predictions} />
      </div>

      <div style={{ marginTop: 24 }}>
        <PredictionsTable predictions={predictions} onChanged={load} />
      </div>
    </div>
  )
}

export default App
