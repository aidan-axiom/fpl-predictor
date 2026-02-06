import { useState } from 'react';
import { useModels, useFeatureImportance, useComparePredictions } from '../hooks/usePredictions';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';

export function Models() {
  const { models, loading: modelsLoading } = useModels();
  const [selectedModel, setSelectedModel] = useState<string | null>(null);
  const { importance, loading: importanceLoading } = useFeatureImportance(selectedModel);

  const availableModels = models.filter((m) => m.available);
  const { comparisons, loading: comparisonsLoading } = useComparePredictions(
    availableModels.map((m) => m.name),
    undefined,
    10
  );

  const topFeatures = importance.slice(0, 20);

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-gray-900">Model Comparison</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {modelsLoading ? (
          <div className="col-span-4 text-center text-gray-500">Loading models...</div>
        ) : (
          models.map((model) => (
            <div
              key={model.name}
              onClick={() => model.available && setSelectedModel(model.name)}
              className={`bg-white rounded-lg shadow p-4 ${
                model.available
                  ? 'cursor-pointer hover:shadow-lg transition-shadow'
                  : 'opacity-50'
              } ${selectedModel === model.name ? 'ring-2 ring-purple-500' : ''}`}
            >
              <div className="flex items-center justify-between mb-2">
                <h3 className="font-semibold capitalize">{model.name.replace('_', ' ')}</h3>
                <span
                  className={`px-2 py-1 text-xs rounded ${
                    model.available
                      ? 'bg-green-100 text-green-800'
                      : 'bg-gray-100 text-gray-500'
                  }`}
                >
                  {model.available ? 'Available' : 'Not Trained'}
                </span>
              </div>
              {model.mae && (
                <div className="text-sm text-gray-500">
                  MAE: {model.mae.toFixed(3)} | RMSE: {model.rmse?.toFixed(3)}
                </div>
              )}
            </div>
          ))
        )}
      </div>

      {selectedModel && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-4 capitalize">
            {selectedModel.replace('_', ' ')} - Feature Importance
          </h2>
          {importanceLoading ? (
            <div className="h-96 flex items-center justify-center text-gray-500">Loading...</div>
          ) : (
            <div className="h-96">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={topFeatures} layout="vertical" margin={{ left: 150 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" />
                  <YAxis type="category" dataKey="feature" width={140} tick={{ fontSize: 12 }} />
                  <Tooltip
                    formatter={(value) => (typeof value === 'number' ? value.toFixed(6) : value)}
                    labelFormatter={(label) => `Feature: ${label}`}
                  />
                  <Bar dataKey="importance" fill="#8b5cf6" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      )}

      {availableModels.length > 1 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-4">Top 10 Predictions Comparison</h2>
          {comparisonsLoading ? (
            <div className="text-center text-gray-500">Loading comparisons...</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      Rank
                    </th>
                    {Object.keys(comparisons).map((model) => (
                      <th
                        key={model}
                        className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase"
                      >
                        {model.replace('_', ' ')}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {Array.from({ length: 10 }).map((_, i) => (
                    <tr key={i}>
                      <td className="px-4 py-3 text-sm text-gray-500">{i + 1}</td>
                      {Object.entries(comparisons).map(([model, predictions]) => {
                        const player = predictions[i];
                        return (
                          <td key={model} className="px-4 py-3">
                            {player ? (
                              <div>
                                <div className="font-medium text-sm">{player.web_name}</div>
                                <div className="text-xs text-gray-500">
                                  {player.team_name} · {player.predicted_points.toFixed(2)} pts
                                </div>
                              </div>
                            ) : (
                              <span className="text-gray-400">-</span>
                            )}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {availableModels.length > 1 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-4">Prediction Agreement</h2>
          <p className="text-gray-600 mb-4">
            Players that appear in the top 10 for all models:
          </p>
          {comparisonsLoading ? (
            <div className="text-center text-gray-500">Loading...</div>
          ) : (
            <div className="flex flex-wrap gap-2">
              {(() => {
                const allTop10 = Object.values(comparisons).map((preds) =>
                  preds.slice(0, 10).map((p) => p.player_id)
                );
                if (allTop10.length === 0) return null;

                const commonIds = allTop10[0].filter((id) =>
                  allTop10.every((list) => list.includes(id))
                );

                const commonPlayers = Object.values(comparisons)[0]
                  ?.filter((p) => commonIds.includes(p.player_id))
                  .slice(0, 10);

                if (!commonPlayers || commonPlayers.length === 0) {
                  return (
                    <span className="text-gray-500">
                      No players appear in top 10 across all models
                    </span>
                  );
                }

                return commonPlayers.map((player) => (
                  <span
                    key={player.player_id}
                    className="px-3 py-1 bg-purple-100 text-purple-800 rounded-full text-sm"
                  >
                    {player.web_name}
                  </span>
                ));
              })()}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
