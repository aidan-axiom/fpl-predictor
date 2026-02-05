import pandas as pd
import numpy as np
from typing import Optional

from ..database.db import Database


class FeatureEngineer:
    POSITION_MAP = {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}

    def __init__(self, db: Database):
        self.db = db

    def build_feature_matrix(
        self, target_gameweek: Optional[int] = None
    ) -> pd.DataFrame:
        players_df = self.db.get_players_df()
        history_df = self.db.get_gameweek_history_df()
        fixtures_df = self.db.get_fixtures_df()
        teams_df = self.db.get_teams_df()

        if target_gameweek is None:
            target_gameweek = self.db.get_next_gameweek()

        features = self._compute_player_features(
            players_df, history_df, fixtures_df, teams_df, target_gameweek
        )

        return features

    def build_training_data(
        self, min_gameweek: int = 5, max_gameweek: Optional[int] = None
    ) -> tuple[pd.DataFrame, pd.Series]:
        history_df = self.db.get_gameweek_history_df()
        players_df = self.db.get_players_df()
        fixtures_df = self.db.get_fixtures_df()
        teams_df = self.db.get_teams_df()

        if max_gameweek is None:
            max_gameweek = history_df["gameweek"].max()

        all_features = []
        all_targets = []

        for gw in range(min_gameweek, max_gameweek + 1):
            features = self._compute_player_features(
                players_df, history_df, fixtures_df, teams_df, gw
            )

            gw_history = history_df[history_df["gameweek"] == gw][
                ["player_id", "total_points"]
            ].copy()
            gw_history.columns = ["player_id", "target_points"]

            merged = features.merge(gw_history, on="player_id", how="inner")

            if not merged.empty:
                all_features.append(merged.drop(columns=["target_points"]))
                all_targets.append(merged["target_points"])

        if not all_features:
            return pd.DataFrame(), pd.Series()

        X = pd.concat(all_features, ignore_index=True)
        y = pd.concat(all_targets, ignore_index=True)

        return X, y

    def _compute_player_features(
        self,
        players_df: pd.DataFrame,
        history_df: pd.DataFrame,
        fixtures_df: pd.DataFrame,
        teams_df: pd.DataFrame,
        target_gameweek: int,
    ) -> pd.DataFrame:
        past_history = history_df[history_df["gameweek"] < target_gameweek].copy()

        features = players_df[
            ["id", "team_id", "position", "now_cost", "status"]
        ].copy()
        features = features.rename(columns={"id": "player_id"})

        features["position_GK"] = (features["position"] == 1).astype(int)
        features["position_DEF"] = (features["position"] == 2).astype(int)
        features["position_MID"] = (features["position"] == 3).astype(int)
        features["position_FWD"] = (features["position"] == 4).astype(int)

        features["is_available"] = (features["status"] == "a").astype(int)
        features = features.drop(columns=["status"])

        rolling_stats = self._compute_rolling_stats(past_history)
        features = features.merge(rolling_stats, on="player_id", how="left")

        form_stats = self._compute_form_stats(past_history, target_gameweek)
        features = features.merge(form_stats, on="player_id", how="left")

        fixture_features = self._compute_fixture_features(
            features, fixtures_df, teams_df, target_gameweek
        )
        features = features.merge(fixture_features, on="player_id", how="left")

        features = features.fillna(0)

        return features

    def _compute_rolling_stats(self, history_df: pd.DataFrame) -> pd.DataFrame:
        if history_df.empty:
            return pd.DataFrame(columns=["player_id"])

        stats_cols = [
            "total_points",
            "minutes",
            "goals_scored",
            "assists",
            "clean_sheets",
            "bonus",
            "bps",
            "expected_goals",
            "expected_assists",
            "expected_goal_involvements",
            "influence",
            "creativity",
            "threat",
        ]

        player_stats = []

        for player_id, group in history_df.groupby("player_id"):
            group = group.sort_values("gameweek")
            row = {"player_id": player_id}

            for col in stats_cols:
                if col not in group.columns:
                    continue

                values = group[col].values

                row[f"{col}_total"] = values.sum()
                row[f"{col}_mean"] = values.mean()

                if len(values) >= 3:
                    row[f"{col}_roll3"] = values[-3:].mean()
                else:
                    row[f"{col}_roll3"] = values.mean()

                if len(values) >= 5:
                    row[f"{col}_roll5"] = values[-5:].mean()
                else:
                    row[f"{col}_roll5"] = values.mean()

            row["games_played"] = len(group)
            row["games_started"] = (group["starts"] == 1).sum() if "starts" in group.columns else 0

            minutes_values = group["minutes"].values
            row["avg_minutes"] = minutes_values.mean()
            row["min_minutes_roll3"] = (
                minutes_values[-3:].min() if len(minutes_values) >= 3 else minutes_values.min()
            )

            player_stats.append(row)

        return pd.DataFrame(player_stats)

    def _compute_form_stats(
        self, history_df: pd.DataFrame, target_gameweek: int
    ) -> pd.DataFrame:
        if history_df.empty:
            return pd.DataFrame(columns=["player_id"])

        recent = history_df[history_df["gameweek"] >= target_gameweek - 5]

        form_stats = []
        for player_id, group in recent.groupby("player_id"):
            row = {"player_id": player_id}

            row["recent_points"] = group["total_points"].sum()
            row["recent_games"] = len(group)
            row["points_per_game_recent"] = (
                row["recent_points"] / row["recent_games"]
                if row["recent_games"] > 0
                else 0
            )

            home_games = group[group["was_home"] == 1]
            away_games = group[group["was_home"] == 0]

            row["home_ppg"] = (
                home_games["total_points"].mean() if len(home_games) > 0 else 0
            )
            row["away_ppg"] = (
                away_games["total_points"].mean() if len(away_games) > 0 else 0
            )

            row["recent_bonus"] = group["bonus"].sum()
            row["bonus_rate"] = (group["bonus"] > 0).mean()

            form_stats.append(row)

        return pd.DataFrame(form_stats)

    def _compute_fixture_features(
        self,
        features_df: pd.DataFrame,
        fixtures_df: pd.DataFrame,
        teams_df: pd.DataFrame,
        target_gameweek: int,
    ) -> pd.DataFrame:
        gw_fixtures = fixtures_df[fixtures_df["gameweek"] == target_gameweek]

        team_fixtures = {}
        for _, f in gw_fixtures.iterrows():
            team_fixtures[f["team_h"]] = {
                "opponent": f["team_a"],
                "is_home": 1,
                "difficulty": f["team_h_difficulty"],
            }
            team_fixtures[f["team_a"]] = {
                "opponent": f["team_h"],
                "is_home": 0,
                "difficulty": f["team_a_difficulty"],
            }

        teams_dict = teams_df.set_index("id").to_dict("index")

        fixture_features = []
        for _, row in features_df.iterrows():
            player_id = row["player_id"]
            team_id = row["team_id"]

            feat = {"player_id": player_id}

            if team_id in team_fixtures:
                tf = team_fixtures[team_id]
                feat["is_home"] = tf["is_home"]
                feat["fixture_difficulty"] = tf["difficulty"]

                opponent_id = tf["opponent"]
                if opponent_id in teams_dict:
                    opp = teams_dict[opponent_id]
                    if tf["is_home"]:
                        feat["opponent_defence_strength"] = opp.get(
                            "strength_defence_away", 0
                        )
                        feat["opponent_attack_strength"] = opp.get(
                            "strength_attack_away", 0
                        )
                    else:
                        feat["opponent_defence_strength"] = opp.get(
                            "strength_defence_home", 0
                        )
                        feat["opponent_attack_strength"] = opp.get(
                            "strength_attack_home", 0
                        )
                else:
                    feat["opponent_defence_strength"] = 0
                    feat["opponent_attack_strength"] = 0
            else:
                feat["is_home"] = 0
                feat["fixture_difficulty"] = 3
                feat["opponent_defence_strength"] = 0
                feat["opponent_attack_strength"] = 0

            fixture_features.append(feat)

        return pd.DataFrame(fixture_features)

    def get_feature_columns(self) -> list[str]:
        return [
            "now_cost",
            "position_GK",
            "position_DEF",
            "position_MID",
            "position_FWD",
            "is_available",
            "total_points_total",
            "total_points_mean",
            "total_points_roll3",
            "total_points_roll5",
            "minutes_mean",
            "minutes_roll3",
            "minutes_roll5",
            "goals_scored_total",
            "goals_scored_roll3",
            "assists_total",
            "assists_roll3",
            "clean_sheets_total",
            "clean_sheets_roll3",
            "bonus_total",
            "bonus_roll3",
            "bps_mean",
            "bps_roll3",
            "expected_goals_mean",
            "expected_goals_roll3",
            "expected_assists_mean",
            "expected_assists_roll3",
            "expected_goal_involvements_mean",
            "expected_goal_involvements_roll3",
            "influence_mean",
            "influence_roll3",
            "creativity_mean",
            "creativity_roll3",
            "threat_mean",
            "threat_roll3",
            "games_played",
            "games_started",
            "avg_minutes",
            "min_minutes_roll3",
            "recent_points",
            "recent_games",
            "points_per_game_recent",
            "home_ppg",
            "away_ppg",
            "recent_bonus",
            "bonus_rate",
            "is_home",
            "fixture_difficulty",
            "opponent_defence_strength",
            "opponent_attack_strength",
        ]
