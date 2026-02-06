import type { Player } from '../types';

interface PlayerCardProps {
  player: Player;
  onClick?: () => void;
}

const positionColors: Record<string, string> = {
  GK: 'bg-yellow-500',
  DEF: 'bg-green-500',
  MID: 'bg-blue-500',
  FWD: 'bg-red-500',
};

export function PlayerCard({ player, onClick }: PlayerCardProps) {
  return (
    <div
      onClick={onClick}
      className={`bg-white rounded-lg shadow p-4 ${onClick ? 'cursor-pointer hover:shadow-lg transition-shadow' : ''}`}
    >
      <div className="flex items-center justify-between mb-2">
        <span
          className={`${positionColors[player.position_name] || 'bg-gray-500'} text-white text-xs px-2 py-1 rounded`}
        >
          {player.position_name}
        </span>
        <span className="text-sm text-gray-500">{player.team_short_name}</span>
      </div>
      <h3 className="font-bold text-lg">{player.web_name}</h3>
      <div className="mt-2 grid grid-cols-2 gap-2 text-sm">
        <div>
          <span className="text-gray-500">Price:</span>
          <span className="ml-1 font-medium">£{player.price}m</span>
        </div>
        <div>
          <span className="text-gray-500">Points:</span>
          <span className="ml-1 font-medium">{player.total_points}</span>
        </div>
        <div>
          <span className="text-gray-500">Form:</span>
          <span className="ml-1 font-medium">{player.form}</span>
        </div>
        <div>
          <span className="text-gray-500">Selected:</span>
          <span className="ml-1 font-medium">{player.selected_by_percent}%</span>
        </div>
      </div>
    </div>
  );
}
