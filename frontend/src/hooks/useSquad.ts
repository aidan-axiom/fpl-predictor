import { useState, useCallback } from 'react';
import { optimizeSquad, type OptimizeSquadParams } from '../api/client';
import type { SquadResult } from '../types';

export function useSquad() {
  const [result, setResult] = useState<SquadResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const optimize = useCallback(async (params: OptimizeSquadParams = {}) => {
    setLoading(true);
    setError(null);
    try {
      const data = await optimizeSquad(params);
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to optimize squad');
    } finally {
      setLoading(false);
    }
  }, []);

  return { result, loading, error, optimize };
}
