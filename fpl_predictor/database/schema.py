import sqlite3
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    short_name TEXT NOT NULL,
    strength INTEGER,
    strength_overall_home INTEGER,
    strength_overall_away INTEGER,
    strength_attack_home INTEGER,
    strength_attack_away INTEGER,
    strength_defence_home INTEGER,
    strength_defence_away INTEGER
);

CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY,
    web_name TEXT NOT NULL,
    first_name TEXT,
    second_name TEXT,
    team_id INTEGER,
    position INTEGER,
    now_cost INTEGER,
    total_points INTEGER,
    points_per_game REAL,
    minutes INTEGER,
    goals_scored INTEGER,
    assists INTEGER,
    clean_sheets INTEGER,
    goals_conceded INTEGER,
    saves INTEGER,
    bonus INTEGER,
    bps INTEGER,
    form REAL,
    selected_by_percent REAL,
    influence REAL,
    creativity REAL,
    threat REAL,
    ict_index REAL,
    expected_goals REAL,
    expected_assists REAL,
    expected_goal_involvements REAL,
    expected_goals_conceded REAL,
    status TEXT,
    chance_of_playing_this_round INTEGER,
    chance_of_playing_next_round INTEGER,
    starts INTEGER,
    FOREIGN KEY (team_id) REFERENCES teams(id)
);

CREATE TABLE IF NOT EXISTS gameweeks (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    deadline_time TEXT,
    finished INTEGER,
    is_current INTEGER,
    is_next INTEGER,
    average_entry_score INTEGER,
    highest_score INTEGER
);

CREATE TABLE IF NOT EXISTS fixtures (
    id INTEGER PRIMARY KEY,
    code INTEGER,
    gameweek INTEGER,
    team_h INTEGER,
    team_a INTEGER,
    team_h_score INTEGER,
    team_a_score INTEGER,
    team_h_difficulty INTEGER,
    team_a_difficulty INTEGER,
    kickoff_time TEXT,
    finished INTEGER,
    FOREIGN KEY (team_h) REFERENCES teams(id),
    FOREIGN KEY (team_a) REFERENCES teams(id)
);

CREATE TABLE IF NOT EXISTS gameweek_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id INTEGER NOT NULL,
    fixture_id INTEGER,
    opponent_team INTEGER,
    gameweek INTEGER NOT NULL,
    total_points INTEGER,
    was_home INTEGER,
    kickoff_time TEXT,
    minutes INTEGER,
    goals_scored INTEGER,
    assists INTEGER,
    clean_sheets INTEGER,
    goals_conceded INTEGER,
    saves INTEGER,
    bonus INTEGER,
    bps INTEGER,
    influence REAL,
    creativity REAL,
    threat REAL,
    ict_index REAL,
    expected_goals REAL,
    expected_assists REAL,
    expected_goal_involvements REAL,
    expected_goals_conceded REAL,
    value INTEGER,
    transfers_balance INTEGER,
    selected INTEGER,
    starts INTEGER,
    FOREIGN KEY (player_id) REFERENCES players(id),
    UNIQUE(player_id, gameweek)
);

CREATE TABLE IF NOT EXISTS past_seasons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id INTEGER NOT NULL,
    season_name TEXT NOT NULL,
    total_points INTEGER,
    minutes INTEGER,
    goals_scored INTEGER,
    assists INTEGER,
    clean_sheets INTEGER,
    goals_conceded INTEGER,
    saves INTEGER,
    bonus INTEGER,
    bps INTEGER,
    start_cost INTEGER,
    end_cost INTEGER,
    FOREIGN KEY (player_id) REFERENCES players(id),
    UNIQUE(player_id, season_name)
);

CREATE INDEX IF NOT EXISTS idx_gameweek_history_player ON gameweek_history(player_id);
CREATE INDEX IF NOT EXISTS idx_gameweek_history_gw ON gameweek_history(gameweek);
CREATE INDEX IF NOT EXISTS idx_fixtures_gameweek ON fixtures(gameweek);
CREATE INDEX IF NOT EXISTS idx_players_team ON players(team_id);
"""


def create_tables(db_path: Path | str) -> None:
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()
