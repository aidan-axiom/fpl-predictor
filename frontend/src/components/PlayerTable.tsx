import type { Player } from '../types';

interface PlayerTableProps {
  players: Player[];
  onPlayerClick?: (player: Player) => void;
  predictedPoints?: Map<number, number>;
}

export function PlayerTable({ players, onPlayerClick, predictedPoints }: PlayerTableProps) {
  return (
    <div className="overflow-x-auto">
      <table className="min-w-full bg-white rounded-lg overflow-hidden shadow">
        <thead className="bg-gray-100">
          <tr>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Player
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Team
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Pos
            </th>
            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
              Price
            </th>
            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
              Points
            </th>
            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
              Form
            </th>
            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
              PPG
            </th>
            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
              xG
            </th>
            <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
              xA
            </th>
            {predictedPoints && (
              <th className="px-4 py-3 text-right text-xs font-medium text-purple-600 uppercase tracking-wider">
                Predicted
              </th>
            )}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">
          {players.map((player) => (
            <tr
              key={player.id}
              onClick={() => onPlayerClick?.(player)}
              className={onPlayerClick ? 'cursor-pointer hover:bg-gray-50' : ''}
            >
              <td className="px-4 py-3 whitespace-nowrap">
                <div className="font-medium text-gray-900">{player.web_name}</div>
                <div className="text-sm text-gray-500">
                  {player.first_name} {player.second_name}
                </div>
              </td>
              <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-500">
                {player.team_short_name}
              </td>
              <td className="px-4 py-3 whitespace-nowrap">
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
              </td>
              <td className="px-4 py-3 whitespace-nowrap text-sm text-right text-gray-900">
                £{player.price}m
              </td>
              <td className="px-4 py-3 whitespace-nowrap text-sm text-right font-medium text-gray-900">
                {player.total_points}
              </td>
              <td className="px-4 py-3 whitespace-nowrap text-sm text-right text-gray-900">
                {player.form}
              </td>
              <td className="px-4 py-3 whitespace-nowrap text-sm text-right text-gray-900">
                {player.points_per_game}
              </td>
              <td className="px-4 py-3 whitespace-nowrap text-sm text-right text-gray-900">
                {player.expected_goals.toFixed(2)}
              </td>
              <td className="px-4 py-3 whitespace-nowrap text-sm text-right text-gray-900">
                {player.expected_assists.toFixed(2)}
              </td>
              {predictedPoints && (
                <td className="px-4 py-3 whitespace-nowrap text-sm text-right">
                  {predictedPoints.has(player.id) ? (
                    <span className="font-semibold text-purple-600">
                      {predictedPoints.get(player.id)!.toFixed(2)}
                    </span>
                  ) : (
                    <span className="text-gray-400">—</span>
                  )}
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
