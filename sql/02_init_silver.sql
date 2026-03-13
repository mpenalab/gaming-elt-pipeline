-- =====================================================================
-- CAPA PLATA: Datos Limpios y Tabulares (Jugadores por Partida)
-- =====================================================================

CREATE TABLE IF NOT EXISTS silver_match_players (
    match_id VARCHAR(50) NOT NULL,
    puuid VARCHAR(100) NOT NULL,
    summoner_name VARCHAR(100),
    champion_name VARCHAR(50),
    team_position VARCHAR(20),
    kills INT,
    deaths INT,
    assists INT,
    kda_ratio NUMERIC(5,2),
    win BOOLEAN,
    damage_dealt INT,
    gold_earned INT,
    game_mode VARCHAR(50),
    game_version VARCHAR(50),
    processed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- La restricción de oro: Un jugador solo puede jugar una vez en la misma partida
    PRIMARY KEY (match_id, puuid)
);

-- Índices analíticos para búsquedas ultrarrápidas
CREATE INDEX IF NOT EXISTS idx_silver_puuid ON silver_match_players(puuid);
CREATE INDEX IF NOT EXISTS idx_silver_champion ON silver_match_players(champion_name);