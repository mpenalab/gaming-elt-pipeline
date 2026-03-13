-- =====================================================================
-- CAPA ORO: Métricas Agregadas y Analíticas por Jugador
-- =====================================================================

-- 1. Creamos la tabla final
CREATE TABLE IF NOT EXISTS gold_player_stats (
    puuid VARCHAR(100) PRIMARY KEY,
    summoner_name VARCHAR(100),
    total_matches INT,
    win_rate NUMERIC(5,2),
    avg_kda NUMERIC(5,2),
    total_kills INT,
    total_deaths INT,
    total_assists INT,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Limpiamos y recalculamos (Estrategia de Full Refresh)
TRUNCATE TABLE gold_player_stats;

-- 3. La Transformación: Agrupamos la Capa Plata para llenar la Capa Oro
INSERT INTO gold_player_stats (
    puuid, summoner_name, total_matches, win_rate, avg_kda, 
    total_kills, total_deaths, total_assists
)
SELECT 
    puuid,
    MAX(summoner_name) AS summoner_name, -- Tomamos el nombre más reciente
    COUNT(match_id) AS total_matches,
    ROUND((SUM(CASE WHEN win THEN 1 ELSE 0 END) * 100.0) / COUNT(match_id), 2) AS win_rate,
    ROUND(AVG(kda_ratio), 2) AS avg_kda,
    SUM(kills) AS total_kills,
    SUM(deaths) AS total_deaths,
    SUM(assists) AS total_assists
FROM silver_match_players
GROUP BY puuid;