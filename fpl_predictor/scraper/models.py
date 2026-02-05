from pydantic import BaseModel
from typing import Optional


class Team(BaseModel):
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


class Player(BaseModel):
    id: int
    web_name: str
    first_name: str
    second_name: str
    team: int
    element_type: int  # 1=GK, 2=DEF, 3=MID, 4=FWD
    now_cost: int
    total_points: int
    points_per_game: str
    minutes: int
    goals_scored: int
    assists: int
    clean_sheets: int
    goals_conceded: int
    saves: int
    bonus: int
    bps: int
    form: str
    selected_by_percent: str
    influence: str
    creativity: str
    threat: str
    ict_index: str
    expected_goals: str
    expected_assists: str
    expected_goal_involvements: str
    expected_goals_conceded: str
    status: str
    chance_of_playing_this_round: Optional[int] = None
    chance_of_playing_next_round: Optional[int] = None
    news: str = ""
    starts: Optional[int] = None
    transfers_in: int = 0
    transfers_out: int = 0


class Gameweek(BaseModel):
    id: int
    name: str
    deadline_time: str
    finished: bool
    is_current: bool
    is_next: bool
    average_entry_score: Optional[int] = None
    highest_score: Optional[int] = None


class GameweekHistory(BaseModel):
    element: int
    fixture: int
    opponent_team: int
    total_points: int
    was_home: bool
    kickoff_time: str
    round: int
    minutes: int
    goals_scored: int
    assists: int
    clean_sheets: int
    goals_conceded: int
    saves: int
    bonus: int
    bps: int
    influence: str
    creativity: str
    threat: str
    ict_index: str
    expected_goals: str
    expected_assists: str
    expected_goal_involvements: str
    expected_goals_conceded: str
    value: int
    transfers_balance: int
    selected: int
    starts: Optional[int] = None


class PlayerFixture(BaseModel):
    id: int
    code: Optional[int] = None
    event: Optional[int] = None
    team_h: int
    team_a: int
    is_home: bool
    difficulty: int
    finished: bool = False
    kickoff_time: Optional[str] = None


class PastSeason(BaseModel):
    season_name: str
    element_code: int
    total_points: int
    minutes: int
    goals_scored: int
    assists: int
    clean_sheets: int
    goals_conceded: int
    saves: int
    bonus: int
    bps: int
    start_cost: int
    end_cost: int


class PlayerSummary(BaseModel):
    history: list[GameweekHistory]
    fixtures: list[PlayerFixture]
    history_past: list[PastSeason]


class Fixture(BaseModel):
    id: int
    code: int
    event: Optional[int]
    team_h: int
    team_a: int
    team_h_score: Optional[int] = None
    team_a_score: Optional[int] = None
    team_h_difficulty: int
    team_a_difficulty: int
    kickoff_time: Optional[str] = None
    finished: bool
    started: bool = False


class BootstrapStatic(BaseModel):
    elements: list[Player]
    teams: list[Team]
    events: list[Gameweek]
