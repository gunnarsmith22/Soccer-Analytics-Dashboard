-- Example queries for the soccer_db database.

-- 1. Top 10 goal contributors in 2025
SELECT p.name, t.name AS team, s.goals, s.assists, s.goals + s.assists AS contributions
FROM player_stats s
JOIN players p ON p.player_id = s.player_id
JOIN teams t ON t.team_id = p.team_id
WHERE s.season = 2025
ORDER BY contributions DESC, s.goals DESC
LIMIT 10;

-- 2. Team totals and shot accuracy per season
SELECT t.name AS team, s.season,
       SUM(s.goals) AS goals,
       SUM(s.shots) AS shots,
       ROUND(SUM(s.shots_on_target) * 1.0 / NULLIF(SUM(s.shots), 0), 3) AS shot_accuracy
FROM player_stats s
JOIN players p ON p.player_id = s.player_id
JOIN teams t ON t.team_id = p.team_id
GROUP BY t.name, s.season
ORDER BY s.season, goals DESC;

-- 3. Goals per 90 minutes for forwards with at least 900 minutes
SELECT p.name, s.season, ROUND(s.goals * 90.0 / s.minutes, 2) AS goals_per_90
FROM player_stats s
JOIN players p ON p.player_id = s.player_id
WHERE p.position = 'FW' AND s.minutes >= 900
ORDER BY goals_per_90 DESC;

-- 4. Most improved scorers from 2024 to 2025
SELECT p.name,
       prev.goals AS goals_2024,
       cur.goals  AS goals_2025,
       cur.goals - prev.goals AS change
FROM player_stats cur
JOIN player_stats prev ON prev.player_id = cur.player_id AND prev.season = 2024
JOIN players p ON p.player_id = cur.player_id
WHERE cur.season = 2025
ORDER BY change DESC
LIMIT 5;

-- 5. Most yellow cards per team
SELECT t.name AS team, SUM(s.yellow_cards) AS yellow_cards
FROM player_stats s
JOIN players p ON p.player_id = s.player_id
JOIN teams t ON t.team_id = p.team_id
GROUP BY t.name
ORDER BY yellow_cards DESC;
