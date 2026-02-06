import { useState, useEffect, useCallback } from 'react';
import { getPlayers, getPlayer, getPlayerHistory, type PlayersParams } from '../api/client';
import type { Player, GameweekHistory } from '../types';

export function usePlayers(params: PlayersParams = {}) {
  const [players, setPlayers] = useState<Player[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchPlayers = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getPlayers(params);
      setPlayers(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch players');
    } finally {
      setLoading(false);
    }
  }, [JSON.stringify(params)]);

  useEffect(() => {
    fetchPlayers();
  }, [fetchPlayers]);

  return { players, loading, error, refetch: fetchPlayers };
}

export function usePlayer(playerId: number | null) {
  const [player, setPlayer] = useState<Player | null>(null);
  const [history, setHistory] = useState<GameweekHistory[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (playerId === null) {
      setPlayer(null);
      setHistory([]);
      return;
    }

    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        const [playerData, historyData] = await Promise.all([
          getPlayer(playerId),
          getPlayerHistory(playerId),
        ]);
        setPlayer(playerData);
        setHistory(historyData);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch player');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [playerId]);

  return { player, history, loading, error };
}
