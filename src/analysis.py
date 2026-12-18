"""Data loading, cleaning and analysis with pandas."""
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

COUNT_COLUMNS = [
    "matches_played", "minutes", "goals", "assists",
    "shots", "shots_on_target", "yellow_cards",
]


def load_data(source: str = "csv") -> pd.DataFrame:
    """Load player stats from the CSVs or PostgreSQL, then clean them and add metrics."""
    if source == "postgres":
        from src.db import get_engine, read_stats  # only needs a database in this mode

        df = read_stats(get_engine())
    elif source == "csv":
        df = _load_csv()
    else:
        raise ValueError(f"Unknown source: {source!r} (use 'csv' or 'postgres')")
    return add_metrics(clean(df))


def _load_csv() -> pd.DataFrame:
    teams = pd.read_csv(DATA_DIR / "teams.csv").rename(columns={"name": "team"})
    players = pd.read_csv(DATA_DIR / "players.csv").rename(columns={"name": "player"})
    stats = pd.read_csv(DATA_DIR / "player_stats.csv")
    df = stats.merge(players, on="player_id").merge(teams, on="team_id")
    return df.drop(columns=["player_id", "team_id"])


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Fix common data problems: duplicates, missing values, impossible numbers."""
    df = df.drop_duplicates(subset=["player", "team", "season"]).copy()
    df[COUNT_COLUMNS] = df[COUNT_COLUMNS].fillna(0).clip(lower=0).astype(int)
    # Shots on target can't exceed shots, and goals can't exceed shots on target.
    df["shots_on_target"] = df[["shots_on_target", "shots"]].min(axis=1)
    df["position"] = df["position"].str.upper().str.strip()
    df["season"] = df["season"].astype(int)
    return df[df["minutes"] > 0].reset_index(drop=True)


def _safe_ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """Divide, returning 0 where the denominator is 0."""
    return (numerator / denominator.where(denominator != 0)).fillna(0)


def add_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Add per-90 rates, conversion rate, shot accuracy and goal contributions."""
    df = df.copy()
    nineties = df["minutes"] / 90
    df["goal_contributions"] = df["goals"] + df["assists"]
    df["goals_per_90"] = (df["goals"] / nineties).round(2)
    df["assists_per_90"] = (df["assists"] / nineties).round(2)
    df["shots_per_90"] = (df["shots"] / nineties).round(2)
    df["conversion_rate"] = _safe_ratio(df["goals"], df["shots"]).round(3)
    df["shot_accuracy"] = _safe_ratio(df["shots_on_target"], df["shots"]).round(3)
    return df


def top_players(df: pd.DataFrame, season: int, n: int = 10) -> pd.DataFrame:
    """Top n players in a season by goals + assists (ties broken by goals)."""
    cols = ["player", "team", "position", "goals", "assists",
            "goal_contributions", "goals_per_90", "conversion_rate"]
    season_df = df[df["season"] == season]
    ranked = season_df.sort_values(["goal_contributions", "goals"], ascending=False)
    return ranked[cols].head(n).reset_index(drop=True)


def team_summary(df: pd.DataFrame, season: int) -> pd.DataFrame:
    """Team totals for a season, with team-level shot accuracy and conversion."""
    season_df = df[df["season"] == season]
    summary = season_df.groupby("team")[["goals", "assists", "shots", "shots_on_target"]].sum()
    summary["shot_accuracy"] = _safe_ratio(summary["shots_on_target"], summary["shots"]).round(3)
    summary["conversion_rate"] = _safe_ratio(summary["goals"], summary["shots"]).round(3)
    return summary.sort_values("goals", ascending=False).reset_index()


def position_summary(df: pd.DataFrame, season: int) -> pd.DataFrame:
    """Average per-90 stats by position for a season."""
    order = ["GK", "DF", "MF", "FW"]
    season_df = df[df["season"] == season]
    summary = season_df.groupby("position")[["goals_per_90", "assists_per_90", "shots_per_90"]].mean()
    summary = summary.reindex([p for p in order if p in summary.index])
    return summary.round(2).reset_index()


def team_goals_by_season(df: pd.DataFrame) -> pd.DataFrame:
    """Total goals per team per season, as a season x team table."""
    return df.pivot_table(index="season", columns="team", values="goals", aggfunc="sum")


def player_history(df: pd.DataFrame, player: str) -> pd.DataFrame:
    """One player's stats across all seasons."""
    history = df[df["player"] == player].sort_values("season")
    if history.empty:
        raise ValueError(f"No player named {player!r}")
    return history.reset_index(drop=True)
