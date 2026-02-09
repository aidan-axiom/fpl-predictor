import { useState, useMemo } from 'react';
import { usePlayers } from '../hooks/usePlayers';
import { useTeams } from '../hooks/useTeams';
import { usePredictions, useModels } from '../hooks/usePredictions';
import { PlayerTable } from '../components/PlayerTable';
import { PlayerModal } from '../components/PlayerModal';
import type { Player } from '../types';

export function Players() {
  const [search, setSearch] = useState('');
  const [position, setPosition] = useState<number | undefined>();
  const [teamId, setTeamId] = useState<number | undefined>();
  const [sortBy, setSortBy] = useState('total_points');
  const [selectedPlayerId, setSelectedPlayerId] = useState<number | null>(null);
  const [selectedModel, setSelectedModel] = useState('lightgbm');

  const { teams } = useTeams();
  const { models } = useModels();
  const availableModels = models.filter((m) => m.available);
  const { predictions } = usePredictions({ model: selectedModel, limit: 500 });

  const predictedPointsMap = useMemo(() => {
    const map = new Map<number, number>();
    for (const p of predictions) {
      map.set(p.player_id, p.predicted_points);
    }
    return map;
  }, [predictions]);

  const { players, loading, error } = usePlayers({
    search: search || undefined,
    position,
    team_id: teamId,
    sort_by: sortBy === 'predicted_points' ? 'total_points' : sortBy,
    limit: 200,
  });

  const positions = [
    { value: undefined, label: 'All Positions' },
    { value: 1, label: 'Goalkeeper' },
    { value: 2, label: 'Defender' },
    { value: 3, label: 'Midfielder' },
    { value: 4, label: 'Forward' },
  ];

  const sortOptions = [
    { value: 'total_points', label: 'Total Points' },
    { value: 'form', label: 'Form' },
    { value: 'now_cost', label: 'Price' },
    { value: 'points_per_game', label: 'PPG' },
    { value: 'expected_goals', label: 'xG' },
    { value: 'expected_assists', label: 'xA' },
    { value: 'selected_by_percent', label: 'Selected %' },
    { value: 'ict_index', label: 'ICT Index' },
    { value: 'predicted_points', label: 'Predicted Pts' },
  ];

  const sortedPlayers = useMemo(() => {
    if (sortBy !== 'predicted_points') return players;
    return [...players].sort((a, b) => {
      const apts = predictedPointsMap.get(a.id) ?? -1;
      const bpts = predictedPointsMap.get(b.id) ?? -1;
      return bpts - apts;
    });
  }, [players, sortBy, predictedPointsMap]);

  const handlePlayerClick = (player: Player) => {
    setSelectedPlayerId(player.id);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Players</h1>
        <span className="text-gray-500">{players.length} players</span>
      </div>

      <div className="bg-white rounded-lg shadow p-4">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Search</label>
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search players..."
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Position</label>
            <select
              value={position ?? ''}
              onChange={(e) => setPosition(e.target.value ? Number(e.target.value) : undefined)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            >
              {positions.map((p) => (
                <option key={p.label} value={p.value ?? ''}>
                  {p.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Team</label>
            <select
              value={teamId ?? ''}
              onChange={(e) => setTeamId(e.target.value ? Number(e.target.value) : undefined)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            >
              <option value="">All Teams</option>
              {teams.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Sort By</label>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            >
              {sortOptions.map((s) => (
                <option key={s.value} value={s.value}>
                  {s.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Model</label>
            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            >
              {availableModels.map((m) => (
                <option key={m.name} value={m.name}>
                  {m.name}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {loading ? (
        <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">Loading...</div>
      ) : error ? (
        <div className="bg-white rounded-lg shadow p-8 text-center text-red-500">{error}</div>
      ) : (
        <PlayerTable players={sortedPlayers} onPlayerClick={handlePlayerClick} predictedPoints={predictedPointsMap} />
      )}

      {selectedPlayerId && (
        <PlayerModal
          playerId={selectedPlayerId}
          onClose={() => setSelectedPlayerId(null)}
          predictedPoints={predictedPointsMap.get(selectedPlayerId)}
        />
      )}
    </div>
  );
}
