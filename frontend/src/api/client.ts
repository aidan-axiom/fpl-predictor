import type {
  Player,
  Team,
  Gameweek,
  GameweekHistory,
  Prediction,
  SquadResult,
  ModelInfo,
  FeatureImportance,
} from '../types';

const BASE_URL = '/api';

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, options);
  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }
  return response.json();
}

export interface PlayersParams {
  position?: number;
  team_id?: number;
  min_price?: number;
  max_price?: number;
  search?: string;
  sort_by?: string;
  limit?: number;
}

export async function getPlayers(params: PlayersParams = {}): Promise<Player[]> {
  const searchParams = new URLSearchParams();
  if (params.position) searchParams.set('position', params.position.toString());
  if (params.team_id) searchParams.set('team_id', params.team_id.toString());
  if (params.min_price) searchParams.set('min_price', params.min_price.toString());
  if (params.max_price) searchParams.set('max_price', params.max_price.toString());
  if (params.search) searchParams.set('search', params.search);
  if (params.sort_by) searchParams.set('sort_by', params.sort_by);
  if (params.limit) searchParams.set('limit', params.limit.toString());

  const query = searchParams.toString();
  return fetchJson<Player[]>(`${BASE_URL}/players${query ? `?${query}` : ''}`);
}

export async function getPlayer(playerId: number): Promise<Player> {
  return fetchJson<Player>(`${BASE_URL}/players/${playerId}`);
}

export async function getPlayerHistory(playerId: number): Promise<GameweekHistory[]> {
  return fetchJson<GameweekHistory[]>(`${BASE_URL}/players/${playerId}/history`);
}

export async function getTeams(): Promise<Team[]> {
  return fetchJson<Team[]>(`${BASE_URL}/teams`);
}

export async function getGameweeks(): Promise<Gameweek[]> {
  return fetchJson<Gameweek[]>(`${BASE_URL}/gameweeks`);
}

export interface PredictionsParams {
  model?: string;
  gameweek?: number;
  limit?: number;
}

export async function getPredictions(params: PredictionsParams = {}): Promise<Prediction[]> {
  const searchParams = new URLSearchParams();
  if (params.model) searchParams.set('model', params.model);
  if (params.gameweek) searchParams.set('gameweek', params.gameweek.toString());
  if (params.limit) searchParams.set('limit', params.limit.toString());

  const query = searchParams.toString();
  return fetchJson<Prediction[]>(`${BASE_URL}/predictions${query ? `?${query}` : ''}`);
}

export async function comparePredictions(
  models: string[],
  gameweek?: number,
  limit?: number
): Promise<Record<string, Prediction[]>> {
  const searchParams = new URLSearchParams();
  searchParams.set('models', models.join(','));
  if (gameweek) searchParams.set('gameweek', gameweek.toString());
  if (limit) searchParams.set('limit', limit.toString());

  return fetchJson<Record<string, Prediction[]>>(
    `${BASE_URL}/predictions/compare?${searchParams.toString()}`
  );
}

export interface OptimizeSquadParams {
  model_name?: string;
  budget?: number;
  max_per_team?: number;
}

export async function optimizeSquad(params: OptimizeSquadParams = {}): Promise<SquadResult> {
  return fetchJson<SquadResult>(`${BASE_URL}/squad/optimize`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      model_name: params.model_name ?? 'lightgbm',
      budget: params.budget ?? 100.0,
      max_per_team: params.max_per_team ?? 3,
    }),
  });
}

export async function getModels(): Promise<ModelInfo[]> {
  return fetchJson<ModelInfo[]>(`${BASE_URL}/models`);
}

export async function getFeatureImportance(modelName: string): Promise<FeatureImportance[]> {
  return fetchJson<FeatureImportance[]>(`${BASE_URL}/models/${modelName}/feature-importance`);
}
