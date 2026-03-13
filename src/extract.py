import sys
from api import get_match_data
from db import load_to_bronze, load_to_silver, update_gold_layer
from transform import transform_match_to_silver

# Partida de prueba (puedes cambiarla por cualquier otra de Riot)
TEST_MATCH_ID = "EUW1_7775579616"

def run_pipeline(match_id: str):
    """
    Ejecuta el pipeline ELT completo para una partida específica.
    """
    print(f"🚀 Iniciando Pipeline ELT para la partida: {match_id}\n")

    # ==========================================
    # 1. EXTRACT (API -> Memoria)
    # ==========================================
    raw_data = get_match_data(match_id)
    if not raw_data:
        print("❌ Extracción fallida. Abortando pipeline.")
        sys.exit(1)

    # ==========================================
    # 2. LOAD BRONZE (Memoria -> DB Capa Bronce)
    # ==========================================
    load_to_bronze(match_id, raw_data)

    # ==========================================
    # 3. TRANSFORM (JSON Crudo -> Lista de Diccionarios)
    # ==========================================
    try:
        silver_records = transform_match_to_silver(match_id, raw_data)
    except Exception as e:
        print(f"❌ Error crítico en la transformación: {e}")
        sys.exit(1)

    # ==========================================
    # 4. LOAD SILVER (Lista de Diccionarios -> DB Capa Plata)
    # ==========================================
    load_to_silver(silver_records)

    print("\n✨ Pipeline completado con éxito. ¡Datos listos para análisis!")

    # ==========================================
    # 5. TRANSFORM GOLD (Actualizar métricas analíticas)
    # ==========================================
    update_gold_layer()

    print("\n✨ Pipeline completado con éxito. ¡Datos listos para análisis!")

if __name__ == "__main__":
    run_pipeline(TEST_MATCH_ID)