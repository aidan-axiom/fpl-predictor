import pickle
from pathlib import Path
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import TimeSeriesSplit

try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

try:
    import lightgbm as lgb
    HAS_LIGHTGBM = True
except ImportError:
    HAS_LIGHTGBM = False


@dataclass
class ModelResult:
    name: str
    mae: float
    rmse: float
    feature_importance: dict[str, float]


class ModelTrainer:
    def __init__(self, feature_columns: list[str]):
        self.feature_columns = feature_columns
        self.models = {}

    def _prepare_features(self, X: pd.DataFrame) -> np.ndarray:
        available_cols = [c for c in self.feature_columns if c in X.columns]
        X_subset = X[available_cols].copy()

        for col in self.feature_columns:
            if col not in X_subset.columns:
                X_subset[col] = 0

        X_subset = X_subset[self.feature_columns]
        return X_subset.values

    def train_ridge(
        self, X: pd.DataFrame, y: pd.Series, alpha: float = 1.0
    ) -> Ridge:
        X_arr = self._prepare_features(X)
        model = Ridge(alpha=alpha)
        model.fit(X_arr, y)
        self.models["ridge"] = model
        return model

    def train_random_forest(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        n_estimators: int = 100,
        max_depth: int = 10,
        random_state: int = 42,
    ) -> RandomForestRegressor:
        X_arr = self._prepare_features(X)
        model = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            n_jobs=-1,
        )
        model.fit(X_arr, y)
        self.models["random_forest"] = model
        return model

    def train_xgboost(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        n_estimators: int = 100,
        max_depth: int = 6,
        learning_rate: float = 0.1,
        random_state: int = 42,
    ):
        if not HAS_XGBOOST:
            raise ImportError("XGBoost is not installed")

        X_arr = self._prepare_features(X)
        model = xgb.XGBRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            random_state=random_state,
            n_jobs=-1,
        )
        model.fit(X_arr, y)
        self.models["xgboost"] = model
        return model

    def train_lightgbm(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        n_estimators: int = 100,
        max_depth: int = 6,
        learning_rate: float = 0.1,
        random_state: int = 42,
    ):
        if not HAS_LIGHTGBM:
            raise ImportError("LightGBM is not installed")

        X_arr = self._prepare_features(X)
        model = lgb.LGBMRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            random_state=random_state,
            n_jobs=-1,
            verbose=-1,
        )
        model.fit(X_arr, y)
        self.models["lightgbm"] = model
        return model

    def train_all(self, X: pd.DataFrame, y: pd.Series) -> dict[str, object]:
        self.train_ridge(X, y)
        self.train_random_forest(X, y)

        if HAS_XGBOOST:
            self.train_xgboost(X, y)

        if HAS_LIGHTGBM:
            self.train_lightgbm(X, y)

        return self.models

    def predict(self, model_name: str, X: pd.DataFrame) -> np.ndarray:
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not trained")

        model = self.models[model_name]
        X_arr = self._prepare_features(X)
        return model.predict(X_arr)

    def evaluate(
        self, model_name: str, X: pd.DataFrame, y: pd.Series
    ) -> ModelResult:
        predictions = self.predict(model_name, X)

        mae = mean_absolute_error(y, predictions)
        rmse = np.sqrt(mean_squared_error(y, predictions))

        model = self.models[model_name]
        importance = self._get_feature_importance(model, model_name)

        return ModelResult(
            name=model_name,
            mae=mae,
            rmse=rmse,
            feature_importance=importance,
        )

    def _get_feature_importance(
        self, model, model_name: str
    ) -> dict[str, float]:
        if model_name == "ridge":
            importance = np.abs(model.coef_)
        elif model_name in ["random_forest", "xgboost", "lightgbm"]:
            importance = model.feature_importances_
        else:
            return {}

        return dict(zip(self.feature_columns, importance))

    def cross_validate(
        self, X: pd.DataFrame, y: pd.Series, n_splits: int = 5
    ) -> dict[str, list[ModelResult]]:
        tscv = TimeSeriesSplit(n_splits=n_splits)
        results = {name: [] for name in ["ridge", "random_forest"]}

        if HAS_XGBOOST:
            results["xgboost"] = []
        if HAS_LIGHTGBM:
            results["lightgbm"] = []

        for train_idx, val_idx in tscv.split(X):
            X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
            y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

            self.train_all(X_train, y_train)

            for model_name in results.keys():
                if model_name in self.models:
                    result = self.evaluate(model_name, X_val, y_val)
                    results[model_name].append(result)

        return results

    def save_model(self, model_name: str, path: Path | str) -> None:
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not trained")

        path = Path(path)
        with open(path, "wb") as f:
            pickle.dump(self.models[model_name], f)

    def load_model(self, model_name: str, path: Path | str) -> None:
        path = Path(path)
        with open(path, "rb") as f:
            self.models[model_name] = pickle.load(f)

    def get_predictions_df(
        self, model_name: str, features_df: pd.DataFrame
    ) -> pd.DataFrame:
        predictions = self.predict(model_name, features_df)

        result = features_df[["player_id"]].copy()
        result["predicted_points"] = predictions

        return result.sort_values("predicted_points", ascending=False)


def print_cv_summary(cv_results: dict[str, list[ModelResult]]) -> None:
    print("\n" + "=" * 60)
    print("Cross-Validation Results")
    print("=" * 60)

    for model_name, results in cv_results.items():
        if not results:
            continue

        maes = [r.mae for r in results]
        rmses = [r.rmse for r in results]

        print(f"\n{model_name.upper()}")
        print(f"  MAE:  {np.mean(maes):.3f} (+/- {np.std(maes):.3f})")
        print(f"  RMSE: {np.mean(rmses):.3f} (+/- {np.std(rmses):.3f})")


def print_feature_importance(result: ModelResult, top_n: int = 15) -> None:
    print(f"\nTop {top_n} Feature Importance ({result.name}):")
    print("-" * 40)

    sorted_features = sorted(
        result.feature_importance.items(), key=lambda x: x[1], reverse=True
    )

    for name, importance in sorted_features[:top_n]:
        print(f"  {name:40s} {importance:.4f}")
