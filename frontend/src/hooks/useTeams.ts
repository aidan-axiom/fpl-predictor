import { useState, useEffect } from 'react';
import { getTeams, getGameweeks } from '../api/client';
import type { Team, Gameweek } from '../types';

export function useTeams() {
  const [teams, setTeams] = useState<Team[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await getTeams();
        setTeams(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch teams');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  return { teams, loading, error };
}

export function useGameweeks() {
  const [gameweeks, setGameweeks] = useState<Gameweek[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await getGameweeks();
        setGameweeks(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch gameweeks');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const currentGameweek = gameweeks.find((gw) => gw.is_current);
  const nextGameweek = gameweeks.find((gw) => gw.is_next);

  return { gameweeks, currentGameweek, nextGameweek, loading, error };
}
