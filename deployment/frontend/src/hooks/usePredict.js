import { useState, useCallback } from 'react';
import { predictImage } from '../services/api';
import toast from 'react-hot-toast';

export default function usePredict() {
  const [result,  setResult]  = useState(null);
  const [loading, setLoading] = useState(false);
  const [error,   setError]   = useState(null);

  const predict = useCallback(async (file) => {
    setLoading(true); setError(null); setResult(null);
    try {
      const d = await predictImage(file);
      setResult(d);
      toast.success('✅ Detected: ' + d.class_name);
    } catch (e) {
      const msg = e.response?.data?.message || 'Prediction failed — check API';
      setError(msg);
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  }, []);

  const reset = useCallback(() => { setResult(null); setError(null); }, []);

  return { result, loading, error, predict, reset };
}
