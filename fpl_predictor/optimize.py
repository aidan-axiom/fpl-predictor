import pandas as pd
from pathlib import Path
from itertools import combinations

from .database import Database
from .features import FeatureEngineer
from .models import ModelTrainer


def optimize_squad(
    db_path: str = "fpl.db",
    model_path: str = "models/lightgbm.pkl",
    model_name: str = "lightgbm",
    budget: float = 100.0,
    max_per_team: int = 3,
):
    """Find optimal 15-player squad."""

    with Database(db_path) as db:
        fe = FeatureEngineer(db)
        trainer = ModelTrainer(fe.get_feature_columns())
        trainer.load_model(model_name, model_path)

        target_gw = db.get_next_gameweek()
        features = fe.build_feature_matrix(target_gameweek=target_gw)
        predictions = trainer.get_predictions_df(model_name, features)

        players_df = db.get_players_df()
        teams_df = db.get_teams_df()

    # Merge data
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

    # Filter available players
    df = df[df["status"] == "a"].copy()

    # Greedy optimization with constraints
    squad = []
    squad_teams = {}
    remaining_budget = budget

    position_needs = {"GK": 2, "DEF": 5, "MID": 5, "FWD": 3}
    position_filled = {"GK": 0, "DEF": 0, "MID": 0, "FWD": 0}

    # Sort by predicted points descending
    df_sorted = df.sort_values("predicted_points", ascending=False)

    # Greedy selection
    for _, player in df_sorted.iterrows():
        pos = player["position_name"]
        team = player["short_name"]
        price = player["price"]

        # Check constraints
        if position_filled[pos] >= position_needs[pos]:
            continue
        if squad_teams.get(team, 0) >= max_per_team:
            continue
        if price > remaining_budget:
            continue

        # Check if we can still fill remaining positions with remaining budget
        positions_left = sum(position_needs[p] - position_filled[p] for p in position_needs) - 1
        if positions_left > 0:
            min_cost_per_remaining = 4.0  # Minimum player cost roughly
            if remaining_budget - price < positions_left * min_cost_per_remaining:
                continue

        # Add player
        squad.append(player)
        position_filled[pos] += 1
        squad_teams[team] = squad_teams.get(team, 0) + 1
        remaining_budget -= price

        # Check if squad complete
        if len(squad) == 15:
            break

    return pd.DataFrame(squad), remaining_budget


def print_squad(squad_df: pd.DataFrame, remaining_budget: float):
    """Print formatted squad."""
    from rich.console import Console
    from rich.table import Table

    console = Console()

    total_points = squad_df["predicted_points"].sum()
    total_cost = squad_df["price"].sum()

    for pos_name, pos_order in [("GK", 1), ("DEF", 2), ("MID", 3), ("FWD", 4)]:
        pos_players = squad_df[squad_df["position"] == pos_order].sort_values(
            "predicted_points", ascending=False
        )

        table = Table(title=f"{pos_name}s", show_header=True)
        table.add_column("Player", style="cyan")
        table.add_column("Team")
        table.add_column("Price", justify="right")
        table.add_column("Predicted", justify="right", style="green")

        for _, p in pos_players.iterrows():
            table.add_row(
                p["web_name"],
                p["short_name"],
                f"£{p['price']:.1f}",
                f"{p['predicted_points']:.2f}",
            )

        console.print(table)
        console.print()

    console.print(f"[bold]Total Predicted Points: {total_points:.2f}[/bold]")
    console.print(f"[bold]Total Cost: £{total_cost:.1f}m[/bold]")
    console.print(f"[bold]Remaining Budget: £{remaining_budget:.1f}m[/bold]")


if __name__ == "__main__":
    squad, remaining = optimize_squad()
    print_squad(squad, remaining)
