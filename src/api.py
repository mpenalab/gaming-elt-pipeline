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

def get_puuid_by_riot_id(game_name: str, tag_line: str) -> str:
    """Busca el PUUID único de un jugador usando su Riot ID."""
    print(f"🔍 Buscando al jugador {game_name}#{tag_line}...")
    
    # Usamos el endpoint regional de cuentas (account-v1)
    url = f"https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
    headers = {"X-Riot-Token": RIOT_API_KEY}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json().get("puuid")
    else:
        print(f"❌ Jugador no encontrado. Código: {response.status_code}")
        return None

def get_recent_match_ids(puuid: str, count: int = 5) -> list:
    """Obtiene una lista con los IDs de las últimas X partidas de un jugador."""
    print(f"📅 Buscando las últimas {count} partidas...")
    
    url = f"https://europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?start=0&count={count}"
    headers = {"X-Riot-Token": RIOT_API_KEY}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        match_ids = response.json()
        print(f"✅ Se encontraron {len(match_ids)} partidas.")
        return match_ids
    else:
        print(f"❌ Error buscando el historial. Código: {response.status_code}")
        return []