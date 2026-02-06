from fastapi import APIRouter, Query, HTTPException
from typing import Optional
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fpl_predictor.database import Database
from .models import PlayerResponse, TeamResponse, GameweekResponse, GameweekHistoryResponse

router = APIRouter(prefix="/api", tags=["players"])

DB_PATH = Path(__file__).parent.parent.parent / "fpl.db"
POSITION_MAP = {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}


def _safe_int(val) -> Optional[int]:
    if val is None:
        return None
    try:
        if math.isnan(val):
            return None
    except (TypeError, ValueError):
        pass
    return int(val)


@router.get("/players", response_model=list[PlayerResponse])
def get_players(
    position: Optional[int] = Query(None, description="Filter by position (1=GK, 2=DEF, 3=MID, 4=FWD)"),
    team_id: Optional[int] = Query(None, description="Filter by team ID"),
    min_price: Optional[float] = Query(None, description="Minimum price in millions"),
    max_price: Optional[float] = Query(None, description="Maximum price in millions"),
    search: Optional[str] = Query(None, description="Search by player name"),
    sort_by: Optional[str] = Query("total_points", description="Sort by field"),
    limit: int = Query(100, description="Number of results to return"),
):
    with Database(DB_PATH) as db:
        players_df = db.get_players_df()
        teams_df = db.get_teams_df()

    teams_dict = teams_df.set_index("id").to_dict("index")

    if position is not None:
        players_df = players_df[players_df["position"] == position]

    if team_id is not None:
        players_df = players_df[players_df["team_id"] == team_id]

    if min_price is not None:
        players_df = players_df[players_df["now_cost"] >= min_price * 10]

    if max_price is not None:
        players_df = players_df[players_df["now_cost"] <= max_price * 10]

    if search:
        search_lower = search.lower()
        players_df = players_df[
            players_df["web_name"].str.lower().str.contains(search_lower, na=False) |
            players_df["first_name"].str.lower().str.contains(search_lower, na=False) |
            players_df["second_name"].str.lower().str.contains(search_lower, na=False)
        ]

    if sort_by in players_df.columns:
        players_df = players_df.sort_values(sort_by, ascending=False)

    players_df = players_df.head(limit)

    results = []
    for _, row in players_df.iterrows():
        team_info = teams_dict.get(row["team_id"], {})
        results.append(PlayerResponse(
            id=row["id"],
            web_name=row["web_name"],
            first_name=row["first_name"],
            second_name=row["second_name"],
            team_id=row["team_id"],
            team_name=team_info.get("name"),
            team_short_name=team_info.get("short_name"),
            position=row["position"],
            position_name=POSITION_MAP.get(row["position"], "UNK"),
            now_cost=row["now_cost"],
            price=row["now_cost"] / 10,
            total_points=row["total_points"],
            points_per_game=row["points_per_game"],
            minutes=row["minutes"],
            goals_scored=row["goals_scored"],
            assists=row["assists"],
            clean_sheets=row["clean_sheets"],
            goals_conceded=row["goals_conceded"],
            saves=row["saves"],
            bonus=row["bonus"],
            bps=row["bps"],
            form=row["form"],
            selected_by_percent=row["selected_by_percent"],
            influence=row["influence"],
            creativity=row["creativity"],
            threat=row["threat"],
            ict_index=row["ict_index"],
            expected_goals=row["expected_goals"],
            expected_assists=row["expected_assists"],
            expected_goal_involvements=row["expected_goal_involvements"],
            status=row["status"],
            chance_of_playing_this_round=_safe_int(row.get("chance_of_playing_this_round")),
            chance_of_playing_next_round=_safe_int(row.get("chance_of_playing_next_round")),
        ))

    return results


@router.get("/players/{player_id}", response_model=PlayerResponse)
def get_player(player_id: int):
    with Database(DB_PATH) as db:
        players_df = db.get_players_df()
        teams_df = db.get_teams_df()

    players_df = players_df.where(players_df.notna(), None)
    player_row = players_df[players_df["id"] == player_id]
    if player_row.empty:
        raise HTTPException(status_code=404, detail="Player not found")

    row = player_row.iloc[0]
    teams_dict = teams_df.set_index("id").to_dict("index")
    team_info = teams_dict.get(row["team_id"], {})

    return PlayerResponse(
        id=row["id"],
        web_name=row["web_name"],
        first_name=row["first_name"],
        second_name=row["second_name"],
        team_id=row["team_id"],
        team_name=team_info.get("name"),
        team_short_name=team_info.get("short_name"),
        position=row["position"],
        position_name=POSITION_MAP.get(row["position"], "UNK"),
        now_cost=row["now_cost"],
        price=row["now_cost"] / 10,
        total_points=row["total_points"],
        points_per_game=row["points_per_game"],
        minutes=row["minutes"],
        goals_scored=row["goals_scored"],
        assists=row["assists"],
        clean_sheets=row["clean_sheets"],
        goals_conceded=row["goals_conceded"],
        saves=row["saves"],
        bonus=row["bonus"],
        bps=row["bps"],
        form=row["form"],
        selected_by_percent=row["selected_by_percent"],
        influence=row["influence"],
        creativity=row["creativity"],
        threat=row["threat"],
        ict_index=row["ict_index"],
        expected_goals=row["expected_goals"],
        expected_assists=row["expected_assists"],
        expected_goal_involvements=row["expected_goal_involvements"],
        status=row["status"],
        chance_of_playing_this_round=row.get("chance_of_playing_this_round"),
        chance_of_playing_next_round=row.get("chance_of_playing_next_round"),
    )


@router.get("/players/{player_id}/history", response_model=list[GameweekHistoryResponse])
def get_player_history(player_id: int):
    with Database(DB_PATH) as db:
        history_df = db.get_gameweek_history_df()

    player_history = history_df[history_df["player_id"] == player_id]
    if player_history.empty:
        return []

    player_history = player_history.sort_values("gameweek", ascending=False)

    results = []
    for _, row in player_history.iterrows():
        results.append(GameweekHistoryResponse(
            player_id=row["player_id"],
            fixture_id=row["fixture_id"],
            opponent_team=row["opponent_team"],
            gameweek=row["gameweek"],
            total_points=row["total_points"],
            was_home=bool(row["was_home"]),
            kickoff_time=row["kickoff_time"] or "",
            minutes=row["minutes"],
            goals_scored=row["goals_scored"],
            assists=row["assists"],
            clean_sheets=row["clean_sheets"],
            goals_conceded=row["goals_conceded"],
            saves=row["saves"],
            bonus=row["bonus"],
            bps=row["bps"],
            influence=row["influence"],
            creativity=row["creativity"],
            threat=row["threat"],
            expected_goals=row["expected_goals"],
            expected_assists=row["expected_assists"],
            value=row["value"],
        ))

    return results


@router.get("/teams", response_model=list[TeamResponse])
def get_teams():
    with Database(DB_PATH) as db:
        teams_df = db.get_teams_df()

    results = []
    for _, row in teams_df.iterrows():
        results.append(TeamResponse(
            id=row["id"],
            name=row["name"],
            short_name=row["short_name"],
            strength=row["strength"],
            strength_overall_home=row["strength_overall_home"],
            strength_overall_away=row["strength_overall_away"],
            strength_attack_home=row["strength_attack_home"],
            strength_attack_away=row["strength_attack_away"],
            strength_defence_home=row["strength_defence_home"],
            strength_defence_away=row["strength_defence_away"],
        ))

    return results


@router.get("/gameweeks", response_model=list[GameweekResponse])
def get_gameweeks():
    with Database(DB_PATH) as db:
        gameweeks_df = db.get_gameweeks_df()

    results = []
    for _, row in gameweeks_df.iterrows():
        results.append(GameweekResponse(
            id=row["id"],
            name=row["name"],
            deadline_time=row["deadline_time"] or "",
            finished=bool(row["finished"]),
            is_current=bool(row["is_current"]),
            is_next=bool(row["is_next"]),
            average_entry_score=_safe_int(row.get("average_entry_score")),
            highest_score=_safe_int(row.get("highest_score")),
        ))

    return results
