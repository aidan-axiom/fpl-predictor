from fastapi import APIRouter, HTTPException
from pathlib import Path

from .models import SquadOptimizeRequest, SquadOptimizeResponse, SquadPlayerResponse
from ..services.squad_service import SquadService

router = APIRouter(prefix="/api", tags=["squad"])

DB_PATH = Path(__file__).parent.parent.parent / "fpl.db"
MODELS_DIR = Path(__file__).parent.parent.parent / "models"

squad_service = SquadService(DB_PATH, MODELS_DIR)


@router.post("/squad/optimize", response_model=SquadOptimizeResponse)
def optimize_squad(request: SquadOptimizeRequest):
    try:
        result = squad_service.optimize_squad(
            model_name=request.model_name,
            budget=request.budget,
            max_per_team=request.max_per_team,
        )
        return SquadOptimizeResponse(
            squad=[SquadPlayerResponse(**p) for p in result["squad"]],
            total_predicted_points=result["total_predicted_points"],
            total_cost=result["total_cost"],
            remaining_budget=result["remaining_budget"],
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=f"Model not found: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
