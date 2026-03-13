import sys
# ¡Importamos las nuevas funciones mágicas!
from api import get_match_data, get_puuid_by_riot_id, get_recent_match_ids
from db import load_to_bronze, load_to_silver, update_gold_layer
from transform import transform_match_to_silver

# El jugador que queremos rastrear (Cámbialo por tu cuenta o la de un pro-player)
TARGET_GAME_NAME = "tukaan"
TARGET_TAG_LINE = "tukan"
MATCHES_TO_FETCH = 50 # Cuántas partidas queremos procesar de golpe

def process_single_match(match_id: str):
    """Procesa una sola partida (ELT). Retorna True si fue exitoso."""
    raw_data = get_match_data(match_id)
    if not raw_data:
        return False

    load_to_bronze(match_id, raw_data)

    try:
        silver_records = transform_match_to_silver(match_id, raw_data)
        load_to_silver(silver_records)
        return True
    except Exception as e:
        print(f"❌ Error en la transformación de {match_id}: {e}")
        return False

def run_automated_pipeline():
    """El Orquestador Maestro que busca al jugador y procesa todo su historial."""
    print(f"🚀 Iniciando Pipeline Automático para: {TARGET_GAME_NAME}#{TARGET_TAG_LINE}\n")

    # 1. Obtener la identidad del jugador
    puuid = get_puuid_by_riot_id(TARGET_GAME_NAME, TARGET_TAG_LINE)
    if not puuid:
        sys.exit(1)

    # 2. Obtener su lista de partidas recientes
    match_ids = get_recent_match_ids(puuid, count=MATCHES_TO_FETCH)
    if not match_ids:
        sys.exit(1)

    # 3. Procesar cada partida en un bucle
    partidas_procesadas = 0
    for match_id in match_ids:
        print(f"\n--- Procesando: {match_id} ---")
        exito = process_single_match(match_id)
        if exito:
            partidas_procesadas += 1

    # 4. Actualizar la Capa Oro una sola vez al final de todo el lote
    print("\n========================================")
    print(f"🏁 Lote terminado. {partidas_procesadas}/{len(match_ids)} partidas procesadas.")
    update_gold_layer()
    print("✨ Pipeline Automático completado.")

if __name__ == "__main__":
    run_automated_pipeline()