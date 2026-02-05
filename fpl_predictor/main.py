import click
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from .scraper import FPLClient
from .database import Database
from .features import FeatureEngineer
from .models import ModelTrainer
from .models.train import print_cv_summary, print_feature_importance

console = Console()


@click.group()
def cli():
    """FPL Points Predictor - Predict Fantasy Premier League player points."""
    pass


@cli.command()
@click.option("--db", default="fpl.db", help="Database path")
def scrape(db: str):
    """Scrape data from the FPL API and store in database."""
    client = FPLClient()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Fetching bootstrap data...", total=None)
        bootstrap = client.get_bootstrap_static_sync()
        progress.update(task, description="[green]Bootstrap data fetched!")

        task = progress.add_task("Fetching fixtures...", total=None)
        fixtures = client.get_fixtures_sync()
        progress.update(task, description="[green]Fixtures fetched!")

        with Database(db) as database:
            task = progress.add_task("Loading bootstrap data...", total=None)
            database.load_bootstrap_static(bootstrap)
            progress.update(task, description="[green]Bootstrap data loaded!")

            task = progress.add_task("Loading fixtures...", total=None)
            database.load_fixtures(fixtures)
            progress.update(task, description="[green]Fixtures loaded!")

            player_ids = database.get_player_ids()

        console.print(f"\n[bold green]Loaded {len(bootstrap.elements)} players, {len(bootstrap.teams)} teams, {len(fixtures)} fixtures[/bold green]")

    console.print(f"\n[yellow]To fetch player histories (slower), run:[/yellow]")
    console.print(f"  [cyan]python -m fpl_predictor.main scrape-histories --db {db}[/cyan]")


@cli.command()
@click.option("--db", default="fpl.db", help="Database path")
@click.option("--limit", default=None, type=int, help="Limit number of players")
def scrape_histories(db: str, limit: int):
    """Scrape detailed player histories (takes longer)."""
    client = FPLClient()

    with Database(db) as database:
        player_ids = database.get_player_ids()

        if limit:
            player_ids = player_ids[:limit]

        console.print(f"[yellow]Fetching history for {len(player_ids)} players...[/yellow]")
        console.print("[dim]This may take a while due to rate limiting.[/dim]\n")

        with Progress(console=console) as progress:
            task = progress.add_task("Fetching player histories...", total=len(player_ids))

            def update_progress(current, total):
                progress.update(task, completed=current)

            summaries = client.get_all_player_summaries_sync(
                player_ids, progress_callback=update_progress
            )

            for player_id, summary in summaries.items():
                database.load_player_summary(player_id, summary)

    console.print(f"\n[bold green]Loaded histories for {len(summaries)} players[/bold green]")


@cli.command()
@click.option("--db", default="fpl.db", help="Database path")
@click.option("--min-gw", default=5, help="Minimum gameweek for training")
@click.option("--model", default="all", type=click.Choice(["ridge", "rf", "xgboost", "lightgbm", "all"]))
@click.option("--cv-splits", default=5, help="Number of cross-validation splits")
@click.option("--save-dir", default="models", help="Directory to save trained models")
def train(db: str, min_gw: int, model: str, cv_splits: int, save_dir: str):
    """Train prediction models on historical data."""
    with Database(db) as database:
        fe = FeatureEngineer(database)

        console.print("[yellow]Building training data...[/yellow]")
        X, y = fe.build_training_data(min_gameweek=min_gw)

        if X.empty:
            console.print("[red]No training data available. Make sure to run scrape-histories first.[/red]")
            return

        console.print(f"[green]Training data: {len(X)} samples, {len(fe.get_feature_columns())} features[/green]")

        trainer = ModelTrainer(fe.get_feature_columns())

        console.print("\n[yellow]Running cross-validation...[/yellow]")
        cv_results = trainer.cross_validate(X, y, n_splits=cv_splits)
        print_cv_summary(cv_results)

        console.print("\n[yellow]Training final models on all data...[/yellow]")
        trainer.train_all(X, y)

        save_path = Path(save_dir)
        save_path.mkdir(exist_ok=True)

        for model_name in trainer.models:
            model_path = save_path / f"{model_name}.pkl"
            trainer.save_model(model_name, model_path)
            console.print(f"[green]Saved {model_name} to {model_path}[/green]")

        best_model = min(cv_results.keys(), key=lambda k: sum(r.mae for r in cv_results[k]) / len(cv_results[k]) if cv_results[k] else float('inf'))
        result = trainer.evaluate(best_model, X, y)
        print_feature_importance(result)


@cli.command()
@click.option("--db", default="fpl.db", help="Database path")
@click.option("--model-path", default="models/xgboost.pkl", help="Path to trained model")
@click.option("--model-name", default="xgboost", help="Model name")
@click.option("--top", default=20, help="Number of top predictions to show")
@click.option("--gameweek", default=None, type=int, help="Target gameweek (default: next)")
def predict(db: str, model_path: str, model_name: str, top: int, gameweek: int):
    """Generate predictions for upcoming gameweek."""
    model_path = Path(model_path)
    if not model_path.exists():
        console.print(f"[red]Model file not found: {model_path}[/red]")
        console.print("[yellow]Run 'train' command first to create models.[/yellow]")
        return

    with Database(db) as database:
        fe = FeatureEngineer(database)
        trainer = ModelTrainer(fe.get_feature_columns())
        trainer.load_model(model_name, model_path)

        target_gw = gameweek or database.get_next_gameweek()
        console.print(f"[yellow]Generating predictions for Gameweek {target_gw}...[/yellow]\n")

        features = fe.build_feature_matrix(target_gameweek=target_gw)
        predictions_df = trainer.get_predictions_df(model_name, features)

        players_df = database.get_players_df()
        teams_df = database.get_teams_df()

        predictions_df = predictions_df.merge(
            players_df[["id", "web_name", "team_id", "position", "now_cost"]],
            left_on="player_id",
            right_on="id",
        )
        predictions_df = predictions_df.merge(
            teams_df[["id", "short_name"]],
            left_on="team_id",
            right_on="id",
            suffixes=("", "_team"),
        )

        position_map = {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}
        predictions_df["position_name"] = predictions_df["position"].map(position_map)
        predictions_df["price"] = predictions_df["now_cost"] / 10

        table = Table(title=f"Top {top} Predicted Points - Gameweek {target_gw}")
        table.add_column("Rank", style="dim")
        table.add_column("Player")
        table.add_column("Team")
        table.add_column("Pos")
        table.add_column("Price", justify="right")
        table.add_column("Predicted", justify="right", style="bold green")

        for i, row in predictions_df.head(top).iterrows():
            rank = predictions_df.index.get_loc(i) + 1
            table.add_row(
                str(rank),
                row["web_name"],
                row["short_name"],
                row["position_name"],
                f"£{row['price']:.1f}",
                f"{row['predicted_points']:.2f}",
            )

        console.print(table)


@cli.command()
@click.option("--db", default="fpl.db", help="Database path")
def status(db: str):
    """Show database status and statistics."""
    db_path = Path(db)
    if not db_path.exists():
        console.print(f"[red]Database not found: {db}[/red]")
        console.print("[yellow]Run 'scrape' command first.[/yellow]")
        return

    with Database(db) as database:
        players = database.get_players_df()
        teams = database.get_teams_df()
        history = database.get_gameweek_history_df()
        fixtures = database.get_fixtures_df()
        gameweeks = database.get_gameweeks_df()

        current_gw = database.get_current_gameweek()
        next_gw = database.get_next_gameweek()

        table = Table(title="Database Status")
        table.add_column("Item", style="cyan")
        table.add_column("Count", justify="right", style="green")

        table.add_row("Players", str(len(players)))
        table.add_row("Teams", str(len(teams)))
        table.add_row("Gameweek History Records", str(len(history)))
        table.add_row("Fixtures", str(len(fixtures)))
        table.add_row("Gameweeks", str(len(gameweeks)))
        table.add_row("Current Gameweek", str(current_gw))
        table.add_row("Next Gameweek", str(next_gw))

        if not history.empty:
            players_with_history = history["player_id"].nunique()
            table.add_row("Players with History", str(players_with_history))

        console.print(table)


if __name__ == "__main__":
    cli()
