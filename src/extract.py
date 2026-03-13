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
    # Formato de ID de partida en Riot: REGION_NUMERO (Ejemplo: LA1_1234567890 o NA1_9876543210)
    # Nota: Pon un ID de partida real de tu región aquí para que funcione la prueba.
    TEST_MATCH_ID = "LA1_1234567890" 
    
    # Ejecutamos la extracción
    raw_data = extract_match_data(TEST_MATCH_ID)
    
    # Imprimimos algunos metadatos para comprobar que el JSON es real
    print("\n✅ ¡Extracción exitosa!")
    print(f"🎮 Modo de juego: {raw_data.get('info', {}).get('gameMode', 'Desconocido')}")
    print(f"⏱️ Duración: {raw_data.get('info', {}).get('gameDuration', 0)} segundos")
    print(f"🛠️ Versión (Parche): {raw_data.get('info', {}).get('gameVersion', 'Desconocida')}")