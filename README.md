# FPL Point Predictor

A machine learning system for predicting Fantasy Premier League player performance points. Scrapes data from the official FPL API, engineers features from historical statistics, trains multiple regression models, and generates predictions to help with squad selection.

## Features

- **Data Scraping**: Fetches player stats, fixtures, and gameweek histories from the FPL API
- **Feature Engineering**: 51 engineered features including rolling averages, form metrics, and fixture difficulty
- **Multiple ML Models**: Ridge Regression, Random Forest, XGBoost, and LightGBM
- **Squad Optimization**: Greedy algorithm to find optimal 15-player lineup within budget constraints
- **CLI Interface**: Simple commands for scraping, training, and predicting

## Installation

### Using Conda (recommended)

```bash
conda env create -f environment.yml
conda activate fpl-predictor
```

### Using pip

```bash
pip install -r requirements.txt
```

## Usage

### 1. Scrape FPL Data

Fetch basic data (players, teams, fixtures):

```bash
python -m fpl_predictor.main scrape
```

Fetch detailed player gameweek histories (slower, rate-limited):

```bash
python -m fpl_predictor.main scrape-histories
```

### 2. Check Database Status

```bash
python -m fpl_predictor.main status
```

### 3. Train Models

Train all available models:

```bash
python -m fpl_predictor.main train --model all
```

Train a specific model:

```bash
python -m fpl_predictor.main train --model xgboost
```

Options:
- `--model`: Choose from `ridge`, `rf`, `xgboost`, `lightgbm`, or `all`
- `--cv-splits`: Number of cross-validation splits (default: 5)
- `--save-dir`: Directory to save trained models (default: `models`)

### 4. Generate Predictions

```bash
python -m fpl_predictor.main predict --model-path models/xgboost.pkl --top 20
```

Options:
- `--model-path`: Path to trained model file
- `--model-name`: Model type (`ridge`, `rf`, `xgboost`, `lightgbm`)
- `--top`: Number of top predictions to display
- `--gameweek`: Specific gameweek to predict (defaults to next)

### 5. Optimize Squad

```bash
python fpl_predictor/optimize.py
```

Finds the optimal 15-player squad within FPL constraints:
- Budget: £100m
- Squad: 2 GK, 5 DEF, 5 MID, 3 FWD
- Maximum 3 players per team

## Project Structure

```
fpl-predictor/
├── fpl_predictor/
│   ├── main.py              # CLI entry point
│   ├── optimize.py          # Squad optimization
│   ├── scraper/
│   │   ├── client.py        # FPL API client
│   │   └── models.py        # Pydantic data models
│   ├── database/
│   │   ├── db.py            # Database operations
│   │   └── schema.py        # SQLite schema
│   ├── features/
│   │   └── engineering.py   # Feature creation
│   └── models/
│       └── train.py         # Model training
├── models/                   # Saved model files
├── fpl.db                    # SQLite database
├── requirements.txt
└── environment.yml
```

## How It Works

1. **Scrape**: Pull data from the official FPL API including player stats, team info, fixtures, and historical gameweek performance
2. **Store**: Save all data in a local SQLite database
3. **Engineer Features**: Create predictive features like rolling averages, form metrics, expected goals, and fixture difficulty ratings
4. **Train**: Use time-series cross-validation to train regression models on historical data
5. **Predict**: Generate point predictions for upcoming gameweeks
6. **Optimize**: Select the best possible squad within budget and position constraints

## Requirements

- Python 3.11+
- httpx
- pandas
- scikit-learn
- xgboost (optional)
- lightgbm (optional)
- click
- rich

See `requirements.txt` for full dependencies.

## License

MIT
