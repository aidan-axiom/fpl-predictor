import { usePlayer } from '../hooks/usePlayers';
import { useTeams } from '../hooks/useTeams';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';

interface PlayerModalProps {
  playerId: number;
  onClose: () => void;
  predictedPoints?: number;
}

export function PlayerModal({ playerId, onClose, predictedPoints }: PlayerModalProps) {
  const { player, history, loading, error } = usePlayer(playerId);
  const { teams } = useTeams();

  const teamsMap = teams.reduce(
    (acc, team) => {
      acc[team.id] = team.short_name;
      return acc;
    },
    {} as Record<number, string>
  );

  if (loading) {
    return (
      <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-8">Loading...</div>
      </div>
    );
  }

  if (error || !player) {
    return (
      <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-8">
          <p className="text-red-500">{error || 'Player not found'}</p>
          <button
            onClick={onClose}
            className="mt-4 px-4 py-2 bg-gray-200 rounded hover:bg-gray-300"
          >
            Close
          </button>
        </div>
      </div>
    );
  }

  const chartData = [...history]
    .reverse()
    .map((h) => ({
      gameweek: `GW${h.gameweek}`,
      points: h.total_points,
      opponent: teamsMap[h.opponent_team] || '?',
      home: h.was_home,
    }));

  return (
    <div
      className="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
      onClick={onClose}
    >
      <div
        className="bg-white rounded-lg p-6 max-w-4xl w-full max-h-[90vh] overflow-y-auto m-4"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex justify-between items-start mb-6">
          <div>
            <h2 className="text-2xl font-bold">{player.web_name}</h2>
            <p className="text-gray-500">
              {player.first_name} {player.second_name}
            </p>
            <div className="flex items-center gap-2 mt-2">
              <span
                className={`px-2 py-1 text-xs rounded ${
                  player.position_name === 'GK'
                    ? 'bg-yellow-100 text-yellow-800'
                    : player.position_name === 'DEF'
                      ? 'bg-green-100 text-green-800'
                      : player.position_name === 'MID'
                        ? 'bg-blue-100 text-blue-800'
                        : 'bg-red-100 text-red-800'
                }`}
              >
                {player.position_name}
              </span>
              <span className="text-gray-600">{player.team_name}</span>
            </div>
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 text-2xl">
            &times;
          </button>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <StatCard label="Price" value={`£${player.price}m`} />
          <StatCard label="Total Points" value={player.total_points} />
          <StatCard label="Form" value={player.form} />
          <StatCard label="PPG" value={player.points_per_game} />
          <StatCard label="Goals" value={player.goals_scored} />
          <StatCard label="Assists" value={player.assists} />
          <StatCard label="xG" value={player.expected_goals.toFixed(2)} />
          <StatCard label="xA" value={player.expected_assists.toFixed(2)} />
          <StatCard label="ICT Index" value={player.ict_index.toFixed(1)} />
          <StatCard label="Bonus" value={player.bonus} />
          <StatCard label="Minutes" value={player.minutes} />
          <StatCard label="Selected" value={`${player.selected_by_percent}%`} />
          {predictedPoints !== undefined && (
            <StatCard label="Predicted Pts" value={predictedPoints.toFixed(2)} highlight />
          )}
        </div>

        {chartData.length > 0 && (
          <div>
            <h3 className="text-lg font-semibold mb-4">Points History</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="gameweek" fontSize={12} />
                  <YAxis fontSize={12} />
                  <Tooltip
                    content={({ active, payload }) => {
                      if (active && payload && payload.length) {
                        const data = payload[0].payload;
                        return (
                          <div className="bg-white border rounded p-2 shadow">
                            <p className="font-medium">{data.gameweek}</p>
                            <p>Points: {data.points}</p>
                            <p>
                              vs {data.opponent} ({data.home ? 'H' : 'A'})
                            </p>
                          </div>
                        );
                      }
                      return null;
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="points"
                    stroke="#8b5cf6"
                    strokeWidth={2}
                    dot={{ fill: '#8b5cf6' }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {history.length > 0 && (
          <div className="mt-6">
            <h3 className="text-lg font-semibold mb-4">Recent Gameweeks</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-3 py-2 text-left">GW</th>
                    <th className="px-3 py-2 text-left">Opponent</th>
                    <th className="px-3 py-2 text-right">Pts</th>
                    <th className="px-3 py-2 text-right">Min</th>
                    <th className="px-3 py-2 text-right">G</th>
                    <th className="px-3 py-2 text-right">A</th>
                    <th className="px-3 py-2 text-right">CS</th>
                    <th className="px-3 py-2 text-right">Bonus</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {history.slice(0, 10).map((h) => (
                    <tr key={h.fixture_id}>
                      <td className="px-3 py-2">{h.gameweek}</td>
                      <td className="px-3 py-2">
                        {teamsMap[h.opponent_team] || h.opponent_team} ({h.was_home ? 'H' : 'A'})
                      </td>
                      <td className="px-3 py-2 text-right font-medium">{h.total_points}</td>
                      <td className="px-3 py-2 text-right">{h.minutes}</td>
                      <td className="px-3 py-2 text-right">{h.goals_scored}</td>
                      <td className="px-3 py-2 text-right">{h.assists}</td>
                      <td className="px-3 py-2 text-right">{h.clean_sheets}</td>
                      <td className="px-3 py-2 text-right">{h.bonus}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function StatCard({ label, value, highlight }: { label: string; value: string | number; highlight?: boolean }) {
  return (
    <div className={`rounded-lg p-3 ${highlight ? 'bg-purple-50' : 'bg-gray-50'}`}>
      <div className={`text-sm ${highlight ? 'text-purple-600' : 'text-gray-500'}`}>{label}</div>
      <div className={`text-lg font-semibold ${highlight ? 'text-purple-700' : ''}`}>{value}</div>
    </div>
  );
}
