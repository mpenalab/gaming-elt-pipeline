from typing import List, Dict, Any
from validate import validate_match_data

def transform_match_to_silver(match_id: str, raw_json: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Transforma el JSON crudo de la Capa Bronce en registros planos para la Capa Plata.
    Convierte la estructura anidada en una lista de diccionarios (filas relacionales).
    """
    print(f"⚙️ Transformando la partida {match_id} a formato tabular...")
    
    # 1. Validación estricta con Pydantic (El Guardián)
    # Si a Riot le da por cambiar la estructura, esto fallará aquí y no ensuciará la base de datos
    try:
        validated_data = validate_match_data(raw_json)
    except Exception as e:
        print(f"❌ Error crítico de validación Pydantic en la partida {match_id}")
        raise ValueError(f"Estructura JSON inválida: {e}")

    silver_records = []
    
    # Extraemos metadatos generales de la partida que se repetirán para cada jugador
    game_mode = validated_data.info.gameMode
    game_version = validated_data.info.gameVersion
    
    # 2. Aplanamiento (Flattening)
    # Iteramos sobre cada uno de los 10 jugadores y creamos una "fila" para nuestra tabla relacional
    for participant in validated_data.info.participants:
        record = {
            "match_id": match_id,
            "puuid": participant.puuid,
            "summoner_name": f"{participant.riotIdGameName}#{participant.riotIdTagLine}",
            "champion_name": participant.championName,
            "champion_name": participant.championName,
            "team_position": participant.teamPosition,
            "kills": participant.kills,
            "deaths": participant.deaths,
            "assists": participant.assists,
            "kda_ratio": participant.kda, # ¡Nuestra propiedad calculada brilla aquí!
            "win": participant.win,
            "damage_dealt": participant.totalDamageDealtToChampions,
            "gold_earned": participant.goldEarned,
            "game_mode": game_mode,
            "game_version": game_version
        }
        silver_records.append(record)
        
    print(f"✅ Transformación exitosa: Se generaron {len(silver_records)} registros de jugadores.")
    return silver_records