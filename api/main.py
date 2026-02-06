from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes import players, predictions, squad

app = FastAPI(
    title="FPL Predictor API",
    description="API for Fantasy Premier League predictions and squad optimization",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(players.router)
app.include_router(predictions.router)
app.include_router(squad.router)


@app.get("/")
def root():
    return {"message": "FPL Predictor API", "docs": "/docs"}


@app.get("/api/health")
def health():
    return {"status": "ok"}
