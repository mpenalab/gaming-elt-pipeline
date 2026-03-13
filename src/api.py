import os
import requests
from dotenv import load_dotenv

# Cargamos las variables de entorno (.env)
load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL")
RIOT_API_KEY = os.getenv("RIOT_API_KEY")

def get_match_data(match_id: str) -> dict:
    """
    Se conecta a la API de Riot Games y descarga el JSON crudo de la partida.
    """
    print(f"📡 Solicitando datos de la partida: {match_id}...")
    
    if not RIOT_API_KEY:
        print("❌ Error: No se encontró la RIOT_API_KEY en el archivo .env")
        return None

    url = f"{API_BASE_URL}/{match_id}"
    headers = {
        "X-Riot-Token": RIOT_API_KEY
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            print("✅ ¡Extracción exitosa desde Riot Games!")
            data = response.json()
            
            # Imprimimos el modo de juego como tenías originalmente
            game_mode = data.get("info", {}).get("gameMode", "UNKNOWN")
            print(f"🎮 Modo de juego: {game_mode}")
            
            return data
        else:
            print(f"❌ Error en la API de Riot: Código {response.status_code}")
            print(f"Detalle: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error de red al intentar conectar con Riot Games: {e}")
        return None