import { useState, useEffect, useCallback } from 'react';
import {
  getPredictions,
  comparePredictions,
  getModels,
  getFeatureImportance,
  type PredictionsParams,
} from '../api/client';
import type { Prediction, ModelInfo, FeatureImportance } from '../types';

export function usePredictions(params: PredictionsParams = {}) {
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchPredictions = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getPredictions(params);
      setPredictions(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch predictions');
    } finally {
      setLoading(false);
    }
  }, [JSON.stringify(params)]);

  useEffect(() => {
    fetchPredictions();
  }, [fetchPredictions]);

  return { predictions, loading, error, refetch: fetchPredictions };
}

export function useComparePredictions(models: string[], gameweek?: number, limit?: number) {
  const [comparisons, setComparisons] = useState<Record<string, Prediction[]>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (models.length === 0) {
      setComparisons({});
      setLoading(false);
      return;
    }

    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await comparePredictions(models, gameweek, limit);
        setComparisons(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to compare predictions');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [JSON.stringify(models), gameweek, limit]);

  return { comparisons, loading, error };
}

export function useModels() {
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await getModels();
        setModels(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch models');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  return { models, loading, error };
}

export function useFeatureImportance(modelName: string | null) {
  const [importance, setImportance] = useState<FeatureImportance[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!modelName) {
      setImportance([]);
      return;
    }

    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await getFeatureImportance(modelName);
        setImportance(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch feature importance');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [modelName]);

  return { importance, loading, error };
}
