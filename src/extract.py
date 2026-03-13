import requests
from typing import Dict, Any
from config import settings

def extract_match_data(match_id: str) -> Dict[str, Any]:
    """
    Extrae los datos crudos de una partida específica desde la API de Riot Games.
    """
    # Construimos la URL uniendo la base (del .env) con el ID de la partida
    url = f"{settings.api_base_url}/{match_id}"
    
    # Práctica Senior: La API Key viaja oculta en los Headers
    headers = {
        "X-Riot-Token": settings.riot_api_key
    }
    
    print(f"📡 Solicitando datos de la partida: {match_id}...")
    
    try:
        # Hacemos la petición GET con un timeout de seguridad de 10 segundos
        response = requests.get(url, headers=headers, timeout=10)
        
        # Si Riot nos devuelve un error (401, 404, 429), esto detonará una excepción controlada
        response.raise_for_status()
        
        # Si todo sale bien, devolvemos el JSON convertido a un diccionario de Python
        return response.json()
        
    except requests.exceptions.HTTPError as err:
        # Manejo de errores específicos de Riot Games
        if response.status_code == 429:
            print("⚠️ Límite de peticiones excedido (Rate Limit). Riot nos está frenando.")
        elif response.status_code in [401, 403]:
            print("❌ Error de Autorización: Tu API Key de Riot está vencida o mal copiada.")
        elif response.status_code == 404:
            print(f"❌ La partida {match_id} no existe o está en otra región.")
        
        raise SystemExit(err) # Detiene el script
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error crítico de conexión a internet: {e}")
        raise SystemExit(e)

if __name__ == "__main__":
    TEST_MATCH_ID = "EUW1_7775579616" 
    
    # 1. Extracción (E)
    raw_data = extract_match_data(TEST_MATCH_ID)
    
    print("\n✅ ¡Extracción exitosa desde Riot Games!")
    print(f"🎮 Modo de juego: {raw_data.get('info', {}).get('gameMode', 'Desconocido')}")
    
    # 2. Carga (L) - Guardamos en PostgreSQL
    from db import load_to_bronze # Lo importamos aquí para la prueba
    load_to_bronze(TEST_MATCH_ID, raw_data)