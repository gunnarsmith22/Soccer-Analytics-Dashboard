-- Soccer Analytics Dashboard schema.
-- Running this file drops and recreates the tables (python main.py --init-db does this for you).

DROP TABLE IF EXISTS player_stats;
DROP TABLE IF EXISTS players;
DROP TABLE IF EXISTS teams;

CREATE TABLE teams (
    team_id INTEGER PRIMARY KEY,
    name    VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE players (
    player_id INTEGER PRIMARY KEY,
    name      VARCHAR(100) NOT NULL,
    position  VARCHAR(2)   NOT NULL CHECK (position IN ('GK', 'DF', 'MF', 'FW')),
    team_id   INTEGER      NOT NULL REFERENCES teams (team_id)
);

CREATE TABLE player_stats (
    player_id       INTEGER NOT NULL REFERENCES players (player_id),
    season          INTEGER NOT NULL,
    matches_played  INTEGER NOT NULL CHECK (matches_played >= 0),
    minutes         INTEGER NOT NULL CHECK (minutes >= 0),
    goals           INTEGER NOT NULL CHECK (goals >= 0),
    assists         INTEGER NOT NULL CHECK (assists >= 0),
    shots           INTEGER NOT NULL CHECK (shots >= 0),
    shots_on_target INTEGER NOT NULL CHECK (shots_on_target >= 0),
    yellow_cards    INTEGER NOT NULL CHECK (yellow_cards >= 0),
    PRIMARY KEY (player_id, season)
);

CREATE INDEX idx_player_stats_season ON player_stats (season);
