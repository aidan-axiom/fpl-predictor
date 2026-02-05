import sqlite3
from pathlib import Path
from typing import Optional

import pandas as pd

from .schema import create_tables
from ..scraper.models import (
    BootstrapStatic,
    PlayerSummary,
    Fixture,
    Team,
    Player,
    Gameweek,
)


class Database:
    def __init__(self, db_path: Path | str = "fpl.db"):
        self.db_path = Path(db_path)
        self.conn: Optional[sqlite3.Connection] = None

    def connect(self) -> None:
        if not self.db_path.exists():
            create_tables(self.db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row

    def close(self) -> None:
        if self.conn:
            self.conn.close()
            self.conn = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def _ensure_connected(self) -> None:
        if self.conn is None:
            self.connect()

    def upsert_team(self, team: Team) -> None:
        self._ensure_connected()
        self.conn.execute(
            """
            INSERT OR REPLACE INTO teams (
                id, name, short_name, strength,
                strength_overall_home, strength_overall_away,
                strength_attack_home, strength_attack_away,
                strength_defence_home, strength_defence_away
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                team.id,
                team.name,
                team.short_name,
                team.strength,
                team.strength_overall_home,
                team.strength_overall_away,
                team.strength_attack_home,
                team.strength_attack_away,
                team.strength_defence_home,
                team.strength_defence_away,
            ),
        )
        self.conn.commit()

    def upsert_player(self, player: Player) -> None:
        self._ensure_connected()
        self.conn.execute(
            """
            INSERT OR REPLACE INTO players (
                id, web_name, first_name, second_name, team_id, position,
                now_cost, total_points, points_per_game, minutes,
                goals_scored, assists, clean_sheets, goals_conceded,
                saves, bonus, bps, form, selected_by_percent,
                influence, creativity, threat, ict_index,
                expected_goals, expected_assists, expected_goal_involvements,
                expected_goals_conceded, status,
                chance_of_playing_this_round, chance_of_playing_next_round, starts
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                player.id,
                player.web_name,
                player.first_name,
                player.second_name,
                player.team,
                player.element_type,
                player.now_cost,
                player.total_points,
                float(player.points_per_game) if player.points_per_game else 0,
                player.minutes,
                player.goals_scored,
                player.assists,
                player.clean_sheets,
                player.goals_conceded,
                player.saves,
                player.bonus,
                player.bps,
                float(player.form) if player.form else 0,
                float(player.selected_by_percent) if player.selected_by_percent else 0,
                float(player.influence) if player.influence else 0,
                float(player.creativity) if player.creativity else 0,
                float(player.threat) if player.threat else 0,
                float(player.ict_index) if player.ict_index else 0,
                float(player.expected_goals) if player.expected_goals else 0,
                float(player.expected_assists) if player.expected_assists else 0,
                float(player.expected_goal_involvements)
                if player.expected_goal_involvements
                else 0,
                float(player.expected_goals_conceded)
                if player.expected_goals_conceded
                else 0,
                player.status,
                player.chance_of_playing_this_round,
                player.chance_of_playing_next_round,
                player.starts,
            ),
        )
        self.conn.commit()

    def upsert_gameweek(self, gw: Gameweek) -> None:
        self._ensure_connected()
        self.conn.execute(
            """
            INSERT OR REPLACE INTO gameweeks (
                id, name, deadline_time, finished, is_current, is_next,
                average_entry_score, highest_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                gw.id,
                gw.name,
                gw.deadline_time,
                gw.finished,
                gw.is_current,
                gw.is_next,
                gw.average_entry_score,
                gw.highest_score,
            ),
        )
        self.conn.commit()

    def upsert_fixture(self, fixture: Fixture) -> None:
        self._ensure_connected()
        self.conn.execute(
            """
            INSERT OR REPLACE INTO fixtures (
                id, code, gameweek, team_h, team_a,
                team_h_score, team_a_score,
                team_h_difficulty, team_a_difficulty,
                kickoff_time, finished
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                fixture.id,
                fixture.code,
                fixture.event,
                fixture.team_h,
                fixture.team_a,
                fixture.team_h_score,
                fixture.team_a_score,
                fixture.team_h_difficulty,
                fixture.team_a_difficulty,
                fixture.kickoff_time,
                fixture.finished,
            ),
        )
        self.conn.commit()

    def upsert_gameweek_history(self, player_id: int, summary: PlayerSummary) -> None:
        self._ensure_connected()
        for h in summary.history:
            self.conn.execute(
                """
                INSERT OR REPLACE INTO gameweek_history (
                    player_id, fixture_id, opponent_team, gameweek, total_points,
                    was_home, kickoff_time, minutes, goals_scored, assists,
                    clean_sheets, goals_conceded, saves, bonus, bps,
                    influence, creativity, threat, ict_index,
                    expected_goals, expected_assists, expected_goal_involvements,
                    expected_goals_conceded, value, transfers_balance, selected, starts
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    player_id,
                    h.fixture,
                    h.opponent_team,
                    h.round,
                    h.total_points,
                    h.was_home,
                    h.kickoff_time,
                    h.minutes,
                    h.goals_scored,
                    h.assists,
                    h.clean_sheets,
                    h.goals_conceded,
                    h.saves,
                    h.bonus,
                    h.bps,
                    float(h.influence) if h.influence else 0,
                    float(h.creativity) if h.creativity else 0,
                    float(h.threat) if h.threat else 0,
                    float(h.ict_index) if h.ict_index else 0,
                    float(h.expected_goals) if h.expected_goals else 0,
                    float(h.expected_assists) if h.expected_assists else 0,
                    float(h.expected_goal_involvements)
                    if h.expected_goal_involvements
                    else 0,
                    float(h.expected_goals_conceded)
                    if h.expected_goals_conceded
                    else 0,
                    h.value,
                    h.transfers_balance,
                    h.selected,
                    h.starts,
                ),
            )
        self.conn.commit()

    def upsert_past_seasons(self, player_id: int, summary: PlayerSummary) -> None:
        self._ensure_connected()
        for ps in summary.history_past:
            self.conn.execute(
                """
                INSERT OR REPLACE INTO past_seasons (
                    player_id, season_name, total_points, minutes,
                    goals_scored, assists, clean_sheets, goals_conceded,
                    saves, bonus, bps, start_cost, end_cost
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    player_id,
                    ps.season_name,
                    ps.total_points,
                    ps.minutes,
                    ps.goals_scored,
                    ps.assists,
                    ps.clean_sheets,
                    ps.goals_conceded,
                    ps.saves,
                    ps.bonus,
                    ps.bps,
                    ps.start_cost,
                    ps.end_cost,
                ),
            )
        self.conn.commit()

    def load_bootstrap_static(self, data: BootstrapStatic) -> None:
        for team in data.teams:
            self.upsert_team(team)
        for player in data.elements:
            self.upsert_player(player)
        for gw in data.events:
            self.upsert_gameweek(gw)

    def load_fixtures(self, fixtures: list[Fixture]) -> None:
        for f in fixtures:
            self.upsert_fixture(f)

    def load_player_summary(self, player_id: int, summary: PlayerSummary) -> None:
        self.upsert_gameweek_history(player_id, summary)
        self.upsert_past_seasons(player_id, summary)

    def get_players_df(self) -> pd.DataFrame:
        self._ensure_connected()
        return pd.read_sql_query("SELECT * FROM players", self.conn)

    def get_teams_df(self) -> pd.DataFrame:
        self._ensure_connected()
        return pd.read_sql_query("SELECT * FROM teams", self.conn)

    def get_gameweek_history_df(self) -> pd.DataFrame:
        self._ensure_connected()
        return pd.read_sql_query("SELECT * FROM gameweek_history", self.conn)

    def get_fixtures_df(self) -> pd.DataFrame:
        self._ensure_connected()
        return pd.read_sql_query("SELECT * FROM fixtures", self.conn)

    def get_gameweeks_df(self) -> pd.DataFrame:
        self._ensure_connected()
        return pd.read_sql_query("SELECT * FROM gameweeks", self.conn)

    def get_current_gameweek(self) -> int:
        self._ensure_connected()
        row = self.conn.execute(
            "SELECT id FROM gameweeks WHERE is_current = 1"
        ).fetchone()
        return row["id"] if row else 1

    def get_next_gameweek(self) -> int:
        self._ensure_connected()
        row = self.conn.execute(
            "SELECT id FROM gameweeks WHERE is_next = 1"
        ).fetchone()
        return row["id"] if row else 1

    def get_player_ids(self) -> list[int]:
        self._ensure_connected()
        rows = self.conn.execute("SELECT id FROM players").fetchall()
        return [row["id"] for row in rows]
