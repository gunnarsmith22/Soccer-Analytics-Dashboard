"""Matplotlib charts. Each function saves a PNG to /charts and returns its path."""
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save files without needing a display
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from src import analysis  # noqa: E402

CHARTS_DIR = Path(__file__).resolve().parent.parent / "charts"
POSITION_COLORS = {"GK": "#8c8c8c", "DF": "#1f77b4", "MF": "#2ca02c", "FW": "#d62728"}


def _save(fig: plt.Figure, filename: str) -> Path:
    CHARTS_DIR.mkdir(exist_ok=True)
    path = CHARTS_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def chart_top_scorers(df: pd.DataFrame, season: int, n: int = 10) -> Path:
    """Horizontal stacked bars: goals and assists for the top n players."""
    top = analysis.top_players(df, season, n).iloc[::-1]  # best player at the top
    labels = top["player"] + " (" + top["team"] + ")"
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(labels, top["goals"], label="Goals", color="#d62728")
    ax.barh(labels, top["assists"], left=top["goals"], label="Assists", color="#1f77b4")
    ax.set_xlabel("Goal contributions")
    ax.set_title(f"Top {n} Players by Goals + Assists ({season})")
    ax.legend(loc="lower right")
    return _save(fig, f"top_scorers_{season}.png")


def chart_team_comparison(df: pd.DataFrame, season: int) -> Path:
    """Grouped bars: goals, assists and shots on target per team."""
    summary = analysis.team_summary(df, season).set_index("team")
    metrics = ["goals", "assists", "shots_on_target"]
    fig, ax = plt.subplots(figsize=(10, 6))
    summary[metrics].plot.bar(ax=ax, rot=20)
    ax.set_ylabel("Total")
    ax.set_xlabel("")
    ax.set_title(f"Team Comparison ({season})")
    ax.legend(["Goals", "Assists", "Shots on target"])
    return _save(fig, f"team_comparison_{season}.png")


def chart_team_trends(df: pd.DataFrame) -> Path:
    """Line chart of each team's total goals across seasons."""
    goals = analysis.team_goals_by_season(df)
    fig, ax = plt.subplots(figsize=(9, 6))
    for team in goals.columns:
        ax.plot(goals.index, goals[team], marker="o", label=team)
    ax.set_xticks(goals.index)
    ax.set_xlabel("Season")
    ax.set_ylabel("Goals")
    ax.set_title("Team Goals by Season")
    ax.legend()
    return _save(fig, "team_goal_trends.png")


def chart_shots_vs_goals(df: pd.DataFrame, season: int) -> Path:
    """Scatter of shots vs goals, colored by position."""
    season_df = df[df["season"] == season]
    fig, ax = plt.subplots(figsize=(9, 6))
    for position, group in season_df.groupby("position"):
        ax.scatter(group["shots"], group["goals"], label=position, alpha=0.75,
                   color=POSITION_COLORS.get(position))
    ax.set_xlabel("Shots")
    ax.set_ylabel("Goals")
    ax.set_title(f"Shots vs Goals by Position ({season})")
    ax.legend(title="Position")
    return _save(fig, f"shots_vs_goals_{season}.png")


def chart_player_trend(df: pd.DataFrame, player: str) -> Path:
    """One player's goals, assists and shots on target over time."""
    history = analysis.player_history(df, player)
    fig, ax = plt.subplots(figsize=(9, 6))
    for column, label in [("goals", "Goals"), ("assists", "Assists"), ("shots_on_target", "Shots on target")]:
        ax.plot(history["season"], history[column], marker="o", label=label)
    ax.set_xticks(history["season"])
    ax.set_xlabel("Season")
    ax.set_title(f"{player}: Performance Over Time")
    ax.legend()
    return _save(fig, f"player_trend_{_slug(player)}.png")
