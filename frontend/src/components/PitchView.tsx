import type { SquadPlayer } from '../types';

interface PitchViewProps {
  squad: SquadPlayer[];
}

export function PitchView({ squad }: PitchViewProps) {
  const goalkeepers = squad.filter((p) => p.position === 1);
  const defenders = squad.filter((p) => p.position === 2);
  const midfielders = squad.filter((p) => p.position === 3);
  const forwards = squad.filter((p) => p.position === 4);

  return (
    <div className="bg-gradient-to-b from-green-600 to-green-700 rounded-lg p-4 relative">
      <div className="absolute inset-0 opacity-20">
        <svg viewBox="0 0 100 150" className="w-full h-full">
          <rect x="0" y="0" width="100" height="150" fill="none" stroke="white" strokeWidth="0.5" />
          <line x1="0" y1="75" x2="100" y2="75" stroke="white" strokeWidth="0.5" />
          <circle cx="50" cy="75" r="10" fill="none" stroke="white" strokeWidth="0.5" />
          <rect x="25" y="0" width="50" height="20" fill="none" stroke="white" strokeWidth="0.5" />
          <rect x="25" y="130" width="50" height="20" fill="none" stroke="white" strokeWidth="0.5" />
        </svg>
      </div>

      <div className="relative space-y-4">
        <PositionRow players={forwards} />
        <PositionRow players={midfielders} />
        <PositionRow players={defenders} />
        <PositionRow players={goalkeepers} />
      </div>
    </div>
  );
}

function PositionRow({ players }: { players: SquadPlayer[] }) {
  return (
    <div className="flex justify-center gap-2 py-2">
      {players.map((player) => (
        <PlayerBadge key={player.player_id} player={player} />
      ))}
    </div>
  );
}

function PlayerBadge({ player }: { player: SquadPlayer }) {
  const bgColor =
    player.position === 1
      ? 'bg-yellow-400'
      : player.position === 2
        ? 'bg-green-400'
        : player.position === 3
          ? 'bg-blue-400'
          : 'bg-red-400';

  return (
    <div className="flex flex-col items-center">
      <div className={`${bgColor} rounded-full w-12 h-12 flex items-center justify-center shadow`}>
        <span className="text-white font-bold text-xs">{player.predicted_points.toFixed(1)}</span>
      </div>
      <div className="bg-white/90 rounded px-2 py-0.5 mt-1 text-xs font-medium shadow">
        {player.web_name}
      </div>
      <div className="text-white text-xs opacity-80">
        {player.team_name} £{player.price}m
      </div>
    </div>
  );
}
