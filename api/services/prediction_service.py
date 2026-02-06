from pathlib import Path
from typing import Optional
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fpl_predictor.database import Database
from fpl_predictor.features import FeatureEngineer
from fpl_predictor.models import ModelTrainer


class PredictionService:
    def __init__(self, db_path: Path, models_dir: Path):
        self.db_path = db_path
        self.models_dir = models_dir
        self.trainers: dict[str, ModelTrainer] = {}
        self._feature_columns: Optional[list[str]] = None

    def _get_feature_columns(self) -> list[str]:
        if self._feature_columns is None:
            with Database(self.db_path) as db:
                fe = FeatureEngineer(db)
                self._feature_columns = fe.get_feature_columns()
        return self._feature_columns

    def _get_trainer(self, model_name: str) -> ModelTrainer:
        if model_name not in self.trainers:
            trainer = ModelTrainer(self._get_feature_columns())
            model_path = self.models_dir / f"{model_name}.pkl"
            if model_path.exists():
                trainer.load_model(model_name, model_path)
                self.trainers[model_name] = trainer
            else:
                raise ValueError(f"Model {model_name} not found at {model_path}")
        return self.trainers[model_name]

    def get_available_models(self) -> list[str]:
        available = []
        for model_name in ["ridge", "random_forest", "xgboost", "lightgbm"]:
            model_path = self.models_dir / f"{model_name}.pkl"
            if model_path.exists():
                available.append(model_name)
        return available

    def get_predictions(
        self,
        model_name: str,
        gameweek: Optional[int] = None,
        limit: int = 50,
    ) -> list[dict]:
        trainer = self._get_trainer(model_name)

        with Database(self.db_path) as db:
            fe = FeatureEngineer(db)

            if gameweek is None:
                gameweek = db.get_next_gameweek()

            features = fe.build_feature_matrix(target_gameweek=gameweek)
            predictions_df = trainer.get_predictions_df(model_name, features)

            players_df = db.get_players_df()
            teams_df = db.get_teams_df()

        teams_dict = teams_df.set_index("id").to_dict("index")

        merged = predictions_df.merge(
            players_df[["id", "web_name", "team_id", "position", "now_cost", "form", "total_points"]],
            left_on="player_id",
            right_on="id",
        )

        merged = merged.head(limit)

        position_map = {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}
        results = []
        for _, row in merged.iterrows():
            team_info = teams_dict.get(row["team_id"], {})
            results.append({
                "player_id": int(row["player_id"]),
                "web_name": row["web_name"],
                "team_name": team_info.get("short_name", ""),
                "position_name": position_map.get(row["position"], "UNK"),
                "price": row["now_cost"] / 10,
                "predicted_points": round(row["predicted_points"], 2),
                "form": row["form"],
                "total_points": int(row["total_points"]),
            })

        return results

    def compare_predictions(
        self,
        model_names: list[str],
        gameweek: Optional[int] = None,
        limit: int = 20,
    ) -> dict[str, list[dict]]:
        results = {}
        for model_name in model_names:
            try:
                results[model_name] = self.get_predictions(model_name, gameweek, limit)
            except ValueError:
                continue
        return results

    def get_feature_importance(self, model_name: str) -> list[dict]:
        trainer = self._get_trainer(model_name)

        if model_name not in trainer.models:
            raise ValueError(f"Model {model_name} not loaded")

        model = trainer.models[model_name]
        feature_columns = self._get_feature_columns()

        if model_name == "ridge":
            import numpy as np
            importance = np.abs(model.coef_)
        elif model_name in ["random_forest", "xgboost", "lightgbm"]:
            importance = model.feature_importances_
        else:
            return []

        feature_importance = list(zip(feature_columns, importance))
        feature_importance.sort(key=lambda x: x[1], reverse=True)

        return [
            {"feature": feat, "importance": round(float(imp), 6)}
            for feat, imp in feature_importance
        ]
