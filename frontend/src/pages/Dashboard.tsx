import { useState } from 'react';
import { Link } from 'react-router-dom';
import { usePredictions, useModels } from '../hooks/usePredictions';
import { useGameweeks } from '../hooks/useTeams';
import { usePlayers } from '../hooks/usePlayers';
import { PlayerModal } from '../components/PlayerModal';

export function Dashboard() {
  const { currentGameweek, nextGameweek } = useGameweeks();
  const { models } = useModels();
  const { predictions, loading: predictionsLoading } = usePredictions({ limit: 10 });
  const { players: topPlayers } = usePlayers({ sort_by: 'total_points', limit: 5 });
  const [selectedPlayerId, setSelectedPlayerId] = useState<number | null>(null);

  const availableModels = models.filter((m) => m.available);

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <div className="text-sm text-gray-500">
          {currentGameweek && <span>Current: GW{currentGameweek.id}</span>}
          {nextGameweek && <span className="ml-4">Next: GW{nextGameweek.id}</span>}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <StatCard
          title="Models Available"
          value={availableModels.length}
          subtitle={`of ${models.length} total`}
          link="/models"
        />
        <StatCard
          title="Next Gameweek"
          value={nextGameweek ? `GW${nextGameweek.id}` : '-'}
          subtitle={nextGameweek?.deadline_time ? new Date(nextGameweek.deadline_time).toLocaleDateString() : ''}
        />
        <StatCard
          title="Top Prediction"
          value={predictions[0]?.predicted_points.toFixed(1) || '-'}
          subtitle={predictions[0]?.web_name || 'Loading...'}
          link="/predictions"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold">Top Predictions</h2>
            <Link to="/predictions" className="text-purple-600 hover:text-purple-800 text-sm">
              View All
            </Link>
          </div>
          {predictionsLoading ? (
            <div className="text-gray-500">Loading...</div>
          ) : (
            <div className="space-y-3">
              {predictions.slice(0, 5).map((p, i) => (
                <div
                  key={p.player_id}
                  className="flex items-center justify-between p-3 bg-gray-50 rounded cursor-pointer hover:bg-gray-100"
                  onClick={() => setSelectedPlayerId(p.player_id)}
                >
                  <div className="flex items-center gap-3">
                    <span className="text-gray-400 w-6">{i + 1}</span>
                    <div>
                      <div className="font-medium">{p.web_name}</div>
                      <div className="text-sm text-gray-500">
                        {p.team_name} · {p.position_name}
                      </div>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold text-purple-600">
                      {p.predicted_points.toFixed(2)}
                    </div>
                    <div className="text-sm text-gray-500">£{p.price}m</div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold">Top Performers</h2>
            <Link to="/players" className="text-purple-600 hover:text-purple-800 text-sm">
              View All
            </Link>
          </div>
          <div className="space-y-3">
            {topPlayers.slice(0, 5).map((p, i) => (
              <div
                key={p.id}
                className="flex items-center justify-between p-3 bg-gray-50 rounded cursor-pointer hover:bg-gray-100"
                onClick={() => setSelectedPlayerId(p.id)}
              >
                <div className="flex items-center gap-3">
                  <span className="text-gray-400 w-6">{i + 1}</span>
                  <div>
                    <div className="font-medium">{p.web_name}</div>
                    <div className="text-sm text-gray-500">
                      {p.team_short_name} · {p.position_name}
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="font-semibold">{p.total_points} pts</div>
                  <div className="text-sm text-gray-500">Form: {p.form}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <QuickLink to="/players" title="Browse Players" description="Search and filter all players" />
        <QuickLink to="/predictions" title="Predictions" description="View model predictions" />
        <QuickLink to="/squad" title="Squad Optimizer" description="Build your optimal squad" />
        <QuickLink to="/models" title="Model Comparison" description="Compare model performance" />
      </div>

      {selectedPlayerId && (
        <PlayerModal playerId={selectedPlayerId} onClose={() => setSelectedPlayerId(null)} />
      )}
    </div>
  );
}

function StatCard({
  title,
  value,
  subtitle,
  link,
}: {
  title: string;
  value: string | number;
  subtitle?: string;
  link?: string;
}) {
  const content = (
    <div className={`bg-white rounded-lg shadow p-6 ${link ? 'hover:shadow-lg transition-shadow' : ''}`}>
      <div className="text-sm text-gray-500 mb-1">{title}</div>
      <div className="text-3xl font-bold text-gray-900">{value}</div>
      {subtitle && <div className="text-sm text-gray-500 mt-1">{subtitle}</div>}
    </div>
  );

  if (link) {
    return <Link to={link}>{content}</Link>;
  }
  return content;
}

function QuickLink({ to, title, description }: { to: string; title: string; description: string }) {
  return (
    <Link
      to={to}
      className="bg-white rounded-lg shadow p-4 hover:shadow-lg transition-shadow block"
    >
      <h3 className="font-semibold text-gray-900">{title}</h3>
      <p className="text-sm text-gray-500 mt-1">{description}</p>
    </Link>
  );
}
