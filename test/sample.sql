-- Verify Table Row Counts
SELECT 'Teams' AS table_name, COUNT(*) AS row_count FROM teams;
SELECT 'Champions' AS table_name, COUNT(*) AS row_count FROM champions;
SELECT 'Players' AS table_name, COUNT(*) AS row_count FROM players;
SELECT 'Matches' AS table_name, COUNT(*) AS row_count FROM matches;
SELECT 'PlayerStats' AS table_name, COUNT(*) AS row_count FROM playerstats;
SELECT 'TeamHistory' AS table_name, COUNT(*) AS row_count FROM teamhistory;

-- Display Sample Data
SELECT * FROM teams LIMIT 10;
SELECT * FROM champions LIMIT 10;
SELECT * FROM players LIMIT 10;
SELECT * FROM matches LIMIT 10;
SELECT * FROM playerstats LIMIT 10;
SELECT * FROM teamhistory LIMIT 10;

-- Join playerstats and matches using the same distribution column 'matchid'
SELECT 
    ps.matchid, 
    ps.playerid, 
    ps.kills, 
    ps.deaths, 
    ps.assists, 
    ps.championplayed, 
    m.date, 
    m.blueteamname, 
    m.redteamname, 
    m.winnerid, 
    m.duration
FROM 
    playerstats ps
JOIN 
    matches m 
ON 
    ps.matchid = m.matchid
LIMIT 100;


-- Additional Verification (Table Columns)
SELECT table_name, column_name
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN ('teams', 'champions', 'players', 'matches', 'playerstats', 'teamhistory');
