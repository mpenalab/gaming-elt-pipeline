-- =====================================================================
-- CAPA BRONCE: Ingesta de Datos Crudos (Riot Games API)
-- =====================================================================
-- Objetivo: Almacenar el JSON exacto que devuelve la API sin alteraciones.

CREATE TABLE IF NOT EXISTS bronze_match_data (
    internal_id SERIAL PRIMARY KEY,
    match_id VARCHAR(50) UNIQUE NOT NULL,
    raw_data JSONB NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Índice para buscar rápidamente por ID de partida (vital para cuando tengamos miles)
CREATE INDEX IF NOT EXISTS idx_bronze_match_id ON bronze_match_data(match_id);