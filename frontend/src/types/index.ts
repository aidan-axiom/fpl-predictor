export interface Player {
  id: number;
  web_name: string;
  first_name: string;
  second_name: string;
  team_id: number;
  team_name: string | null;
  team_short_name: string | null;
  position: number;
  position_name: string;
  now_cost: number;
  price: number;
  total_points: number;
  points_per_game: number;
  minutes: number;
  goals_scored: number;
  assists: number;
  clean_sheets: number;
  goals_conceded: number;
  saves: number;
  bonus: number;
  bps: number;
  form: number;
  selected_by_percent: number;
  influence: number;
  creativity: number;
  threat: number;
  ict_index: number;
  expected_goals: number;
  expected_assists: number;
  expected_goal_involvements: number;
  status: string;
  chance_of_playing_this_round: number | null;
  chance_of_playing_next_round: number | null;
}

export interface Team {
  id: number;
  name: string;
  short_name: string;
  strength: number;
  strength_overall_home: number;
  strength_overall_away: number;
  strength_attack_home: number;
  strength_attack_away: number;
  strength_defence_home: number;
  strength_defence_away: number;
}

export interface Gameweek {
  id: number;
  name: string;
  deadline_time: string;
  finished: boolean;
  is_current: boolean;
  is_next: boolean;
  average_entry_score: number | null;
  highest_score: number | null;
}

export interface GameweekHistory {
  player_id: number;
  fixture_id: number;
  opponent_team: number;
  gameweek: number;
  total_points: number;
  was_home: boolean;
  kickoff_time: string;
  minutes: number;
  goals_scored: number;
  assists: number;
  clean_sheets: number;
  goals_conceded: number;
  saves: number;
  bonus: number;
  bps: number;
  influence: number;
  creativity: number;
  threat: number;
  expected_goals: number;
  expected_assists: number;
  value: number;
}

export interface Prediction {
  player_id: number;
  web_name: string;
  team_name: string;
  position_name: string;
  price: number;
  predicted_points: number;
  form: number;
  total_points: number;
}

export interface SquadPlayer {
  player_id: number;
  web_name: string;
  team_name: string;
  position: number;
  position_name: string;
  price: number;
  predicted_points: number;
}

export interface SquadResult {
  squad: SquadPlayer[];
  total_predicted_points: number;
  total_cost: number;
  remaining_budget: number;
}

export interface ModelInfo {
  name: string;
  available: boolean;
  mae?: number;
  rmse?: number;
}

export interface FeatureImportance {
  feature: string;
  importance: number;
}
