import { useState, useEffect } from 'react';
import { useSquad } from '../hooks/useSquad';
import { useModels } from '../hooks/usePredictions';
import { PitchView } from '../components/PitchView';

export function Squad() {
  const { models } = useModels();
  const { result, loading, error, optimize } = useSquad();
  const [modelName, setModelName] = useState('lightgbm');
  const [budget, setBudget] = useState(100);
  const [maxPerTeam, setMaxPerTeam] = useState(3);

  const availableModels = models.filter((m) => m.available);

  useEffect(() => {
    optimize({ model_name: modelName, budget, max_per_team: maxPerTeam });
  }, []);

  const handleOptimize = () => {
    optimize({ model_name: modelName, budget, max_per_team: maxPerTeam });
  };

  const positionColors: Record<string, string> = {
    GK: 'bg-yellow-100 text-yellow-800 border-yellow-300',
    DEF: 'bg-green-100 text-green-800 border-green-300',
    MID: 'bg-blue-100 text-blue-800 border-blue-300',
    FWD: 'bg-red-100 text-red-800 border-red-300',
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-gray-900">Squad Optimizer</h1>

      <div className="bg-white rounded-lg shadow p-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Model</label>
            <select
              value={modelName}
              onChange={(e) => setModelName(e.target.value)}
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
            <label className="block text-sm font-medium text-gray-700 mb-1">Budget (£m)</label>
            <input
              type="number"
              value={budget}
              onChange={(e) => setBudget(Number(e.target.value))}
              min={50}
              max={150}
              step={0.5}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Max Per Team</label>
            <select
              value={maxPerTeam}
              onChange={(e) => setMaxPerTeam(Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
            >
              <option value={2}>2</option>
              <option value={3}>3</option>
            </select>
          </div>

          <div className="flex items-end">
            <button
              onClick={handleOptimize}
              disabled={loading}
              className="w-full px-4 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 disabled:bg-purple-300 transition-colors"
            >
              {loading ? 'Optimizing...' : 'Optimize Squad'}
            </button>
          </div>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700">{error}</div>
      )}

      {result && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <div className="bg-white rounded-lg shadow p-6 mb-6">
              <h2 className="text-xl font-semibold mb-4">Squad Summary</h2>
              <div className="grid grid-cols-3 gap-4">
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <div className="text-2xl font-bold text-purple-600">
                    {result.total_predicted_points.toFixed(1)}
                  </div>
                  <div className="text-sm text-gray-500">Predicted Points</div>
                </div>
                <div className="text-center p-4 bg-gray-50 rounded-lg">
                  <div className="text-2xl font-bold">£{result.total_cost.toFixed(1)}m</div>
                  <div className="text-sm text-gray-500">Total Cost</div>
                </div>
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <div className="text-2xl font-bold text-green-600">
                    £{result.remaining_budget.toFixed(1)}m
                  </div>
                  <div className="text-sm text-gray-500">Remaining</div>
                </div>
              </div>
            </div>

            <PitchView squad={result.squad} />
          </div>

          <div className="bg-white rounded-lg shadow overflow-hidden">
            <div className="p-4 border-b bg-gray-50">
              <h2 className="text-xl font-semibold">Squad List</h2>
            </div>
            <div className="divide-y">
              {['GK', 'DEF', 'MID', 'FWD'].map((pos) => {
                const posPlayers = result.squad.filter((p) => p.position_name === pos);
                if (posPlayers.length === 0) return null;

                return (
                  <div key={pos} className="p-4">
                    <h3
                      className={`text-sm font-medium mb-2 px-2 py-1 rounded inline-block ${positionColors[pos]}`}
                    >
                      {pos === 'GK'
                        ? 'Goalkeepers'
                        : pos === 'DEF'
                          ? 'Defenders'
                          : pos === 'MID'
                            ? 'Midfielders'
                            : 'Forwards'}
                    </h3>
                    <div className="space-y-2 mt-2">
                      {posPlayers.map((p) => (
                        <div
                          key={p.player_id}
                          className="flex items-center justify-between p-2 bg-gray-50 rounded"
                        >
                          <div>
                            <span className="font-medium">{p.web_name}</span>
                            <span className="text-gray-500 ml-2 text-sm">{p.team_name}</span>
                          </div>
                          <div className="text-right">
                            <span className="font-semibold text-purple-600">
                              {p.predicted_points.toFixed(2)}
                            </span>
                            <span className="text-gray-500 ml-2 text-sm">£{p.price}m</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
