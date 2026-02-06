from pathlib import Path
from typing import Optional
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fpl_predictor.database import Database
from fpl_predictor.features import FeatureEngineer
from fpl_predictor.models import ModelTrainer


class SquadService:
    def __init__(self, db_path: Path, models_dir: Path):
        self.db_path = db_path
        self.models_dir = models_dir

    def optimize_squad(
        self,
        model_name: str = "lightgbm",
        budget: float = 100.0,
        max_per_team: int = 3,
    ) -> dict:
        model_path = self.models_dir / f"{model_name}.pkl"

        with Database(self.db_path) as db:
            fe = FeatureEngineer(db)
            trainer = ModelTrainer(fe.get_feature_columns())
            trainer.load_model(model_name, model_path)

            target_gw = db.get_next_gameweek()
            features = fe.build_feature_matrix(target_gameweek=target_gw)
            predictions = trainer.get_predictions_df(model_name, features)

            players_df = db.get_players_df()
            teams_df = db.get_teams_df()

        df = predictions.merge(
            players_df[["id", "web_name", "team_id", "position", "now_cost", "status"]],
            left_on="player_id",
            right_on="id",
        )
        df = df.merge(
            teams_df[["id", "short_name"]],
            left_on="team_id",
            right_on="id",
            suffixes=("", "_team"),
        )

        df["price"] = df["now_cost"] / 10
        df["position_name"] = df["position"].map({1: "GK", 2: "DEF", 3: "MID", 4: "FWD"})

        df = df[df["status"] == "a"].copy()

        squad = []
        squad_teams = {}
        remaining_budget = budget

        position_needs = {"GK": 2, "DEF": 5, "MID": 5, "FWD": 3}
        position_filled = {"GK": 0, "DEF": 0, "MID": 0, "FWD": 0}

        df_sorted = df.sort_values("predicted_points", ascending=False)

        for _, player in df_sorted.iterrows():
            pos = player["position_name"]
            team = player["short_name"]
            price = player["price"]

            if position_filled[pos] >= position_needs[pos]:
                continue
            if squad_teams.get(team, 0) >= max_per_team:
                continue
            if price > remaining_budget:
                continue

            positions_left = sum(position_needs[p] - position_filled[p] for p in position_needs) - 1
            if positions_left > 0:
                min_cost_per_remaining = 4.0
                if remaining_budget - price < positions_left * min_cost_per_remaining:
                    continue

            squad.append({
                "player_id": int(player["player_id"]),
                "web_name": player["web_name"],
                "team_name": player["short_name"],
                "position": int(player["position"]),
                "position_name": pos,
                "price": round(price, 1),
                "predicted_points": round(player["predicted_points"], 2),
            })
            position_filled[pos] += 1
            squad_teams[team] = squad_teams.get(team, 0) + 1
            remaining_budget -= price

            if len(squad) == 15:
                break

        total_predicted = sum(p["predicted_points"] for p in squad)
        total_cost = sum(p["price"] for p in squad)

        squad.sort(key=lambda x: (x["position"], -x["predicted_points"]))

        return {
            "squad": squad,
            "total_predicted_points": round(total_predicted, 2),
            "total_cost": round(total_cost, 1),
            "remaining_budget": round(remaining_budget, 1),
        }
