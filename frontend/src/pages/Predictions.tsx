import { useState } from 'react';
import { usePredictions, useModels } from '../hooks/usePredictions';
import { useGameweeks } from '../hooks/useTeams';
import { PlayerModal } from '../components/PlayerModal';

export function Predictions() {
  const { models } = useModels();
  const { gameweeks, nextGameweek } = useGameweeks();
  const [selectedModel, setSelectedModel] = useState('lightgbm');
  const [selectedGameweek, setSelectedGameweek] = useState<number | undefined>();
  const [selectedPlayerId, setSelectedPlayerId] = useState<number | null>(null);

  const availableModels = models.filter((m) => m.available);
  const { predictions, loading, error } = usePredictions({
    model: selectedModel,
    gameweek: selectedGameweek,
    limit: 100,
  });

  const positionColors: Record<string, string> = {
    GK: 'bg-yellow-100 text-yellow-800',
    DEF: 'bg-green-100 text-green-800',
    MID: 'bg-blue-100 text-blue-800',
    FWD: 'bg-red-100 text-red-800',
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Predictions</h1>
        {nextGameweek && (
          <span className="text-gray-500">
            Predicting for GW{selectedGameweek || nextGameweek.id}
          </span>
        )}
      </div>

      <div className="bg-white rounded-lg shadow p-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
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

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Gameweek</label>
            <select
              value={selectedGameweek ?? ''}
              onChange={(e) =>
                setSelectedGameweek(e.target.value ? Number(e.target.value) : undefined)
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            >
              <option value="">Next Gameweek</option>
              {gameweeks
                .filter((gw) => !gw.finished)
                .map((gw) => (
                  <option key={gw.id} value={gw.id}>
                    {gw.name}
                  </option>
                ))}
            </select>
          </div>
        </div>
      </div>

      {loading ? (
        <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
          Loading predictions...
        </div>
      ) : error ? (
        <div className="bg-white rounded-lg shadow p-8 text-center text-red-500">{error}</div>
      ) : (
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <table className="min-w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Rank
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Player
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Team
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Position
                </th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                  Price
                </th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                  Form
                </th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                  Total Pts
                </th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                  Predicted
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {predictions.map((p, i) => (
                <tr
                  key={p.player_id}
                  className="hover:bg-gray-50 cursor-pointer"
                  onClick={() => setSelectedPlayerId(p.player_id)}
                >
                  <td className="px-4 py-3 text-sm text-gray-500">{i + 1}</td>
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">{p.web_name}</td>
                  <td className="px-4 py-3 text-sm text-gray-500">{p.team_name}</td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-1 text-xs rounded ${positionColors[p.position_name]}`}>
                      {p.position_name}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-sm text-right text-gray-900">£{p.price}m</td>
                  <td className="px-4 py-3 text-sm text-right text-gray-900">{p.form}</td>
                  <td className="px-4 py-3 text-sm text-right text-gray-900">{p.total_points}</td>
                  <td className="px-4 py-3 text-right">
                    <span className="font-semibold text-purple-600">
                      {p.predicted_points.toFixed(2)}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {selectedPlayerId && (
        <PlayerModal playerId={selectedPlayerId} onClose={() => setSelectedPlayerId(null)} />
      )}
    </div>
  );
}
