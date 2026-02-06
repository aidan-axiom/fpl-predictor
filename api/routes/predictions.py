from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from pathlib import Path

from .models import PredictionResponse, ModelInfoResponse, FeatureImportanceResponse
from ..services.prediction_service import PredictionService

router = APIRouter(prefix="/api", tags=["predictions"])

DB_PATH = Path(__file__).parent.parent.parent / "fpl.db"
MODELS_DIR = Path(__file__).parent.parent.parent / "models"

prediction_service = PredictionService(DB_PATH, MODELS_DIR)


@router.get("/predictions", response_model=list[PredictionResponse])
def get_predictions(
    model: str = Query("lightgbm", description="Model name"),
    gameweek: Optional[int] = Query(None, description="Target gameweek"),
    limit: int = Query(50, description="Number of results"),
):
    try:
        predictions = prediction_service.get_predictions(model, gameweek, limit)
        return [PredictionResponse(**p) for p in predictions]
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/predictions/compare")
def compare_predictions(
    models: str = Query("lightgbm,xgboost", description="Comma-separated model names"),
    gameweek: Optional[int] = Query(None, description="Target gameweek"),
    limit: int = Query(20, description="Number of results per model"),
):
    model_list = [m.strip() for m in models.split(",")]
    try:
        return prediction_service.compare_predictions(model_list, gameweek, limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models", response_model=list[ModelInfoResponse])
def get_models():
    available = prediction_service.get_available_models()
    all_models = ["ridge", "random_forest", "xgboost", "lightgbm"]

    return [
        ModelInfoResponse(name=name, available=name in available)
        for name in all_models
    ]


@router.get("/models/{model_name}/feature-importance", response_model=list[FeatureImportanceResponse])
def get_feature_importance(model_name: str):
    try:
        importance = prediction_service.get_feature_importance(model_name)
        return [FeatureImportanceResponse(**fi) for fi in importance]
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
