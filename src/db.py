"""Database connection and loading.

The connection string comes from the DATABASE_URL environment variable,
usually set in a .env file (see .env.example).
"""
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SCHEMA_FILE = ROOT / "sql" / "schema.sql"

# Load order matters: players reference teams, stats reference players.
TABLES = ["teams", "players", "player_stats"]

STATS_QUERY = """
SELECT p.name AS player,
       p.position,
       t.name AS team,
       s.season,
       s.matches_played,
       s.minutes,
       s.goals,
       s.assists,
       s.shots,
       s.shots_on_target,
       s.yellow_cards
FROM player_stats s
JOIN players p ON p.player_id = s.player_id
JOIN teams t ON t.team_id = p.team_id
"""


def get_engine() -> Engine:
    """Create a SQLAlchemy engine from DATABASE_URL."""
    load_dotenv(ROOT / ".env")
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError(
            "DATABASE_URL is not set. Copy .env.example to .env and fill in your connection string."
        )
    return create_engine(url)


def init_db(engine: Engine) -> None:
    """Create the tables (dropping old ones) and load the CSVs from /data."""
    statements = [s.strip() for s in SCHEMA_FILE.read_text().split(";") if s.strip()]
    with engine.begin() as conn:
        for statement in statements:
            conn.execute(text(statement))
        for table in TABLES:
            df = pd.read_csv(DATA_DIR / f"{table}.csv")
            df.to_sql(table, conn, if_exists="append", index=False)
    print(f"Loaded {', '.join(TABLES)} into the database.")


def read_stats(engine: Engine) -> pd.DataFrame:
    """Return one row per player per season, joined with player and team names."""
    with engine.connect() as conn:
        return pd.read_sql(text(STATS_QUERY), conn)
