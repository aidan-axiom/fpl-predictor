from pydantic import BaseModel
from typing import Optional


class PlayerResponse(BaseModel):
    id: int
    web_name: str
    first_name: str
    second_name: str
    team_id: int
    team_name: Optional[str] = None
    team_short_name: Optional[str] = None
    position: int
    position_name: str
    now_cost: int
    price: float
    total_points: int
    points_per_game: float
    minutes: int
    goals_scored: int
    assists: int
    clean_sheets: int
    goals_conceded: int
    saves: int
    bonus: int
    bps: int
    form: float
    selected_by_percent: float
    influence: float
    creativity: float
    threat: float
    ict_index: float
    expected_goals: float
    expected_assists: float
    expected_goal_involvements: float
    status: str
    chance_of_playing_this_round: Optional[int] = None
    chance_of_playing_next_round: Optional[int] = None


class TeamResponse(BaseModel):
    id: int
    name: str
    short_name: str
    strength: int
    strength_overall_home: int
    strength_overall_away: int
    strength_attack_home: int
    strength_attack_away: int
    strength_defence_home: int
    strength_defence_away: int


class GameweekResponse(BaseModel):
    id: int
    name: str
    deadline_time: str
    finished: bool
    is_current: bool
    is_next: bool
    average_entry_score: Optional[int] = None
    highest_score: Optional[int] = None


class GameweekHistoryResponse(BaseModel):
    player_id: int
    fixture_id: int
    opponent_team: int
    gameweek: int
    total_points: int
    was_home: bool
    kickoff_time: str
    minutes: int
    goals_scored: int
    assists: int
    clean_sheets: int
    goals_conceded: int
    saves: int
    bonus: int
    bps: int
    influence: float
    creativity: float
    threat: float
    expected_goals: float
    expected_assists: float
    value: int


class PredictionResponse(BaseModel):
    player_id: int
    web_name: str
    team_name: str
    position_name: str
    price: float
    predicted_points: float
    form: float
    total_points: int


class SquadPlayerResponse(BaseModel):
    player_id: int
    web_name: str
    team_name: str
    position: int
    position_name: str
    price: float
    predicted_points: float


class SquadOptimizeRequest(BaseModel):
    model_name: str = "lightgbm"
    budget: float = 100.0
    max_per_team: int = 3


class SquadOptimizeResponse(BaseModel):
    squad: list[SquadPlayerResponse]
    total_predicted_points: float
    total_cost: float
    remaining_budget: float


class ModelInfoResponse(BaseModel):
    name: str
    available: bool
    mae: Optional[float] = None
    rmse: Optional[float] = None


class FeatureImportanceResponse(BaseModel):
    feature: str
    importance: float
