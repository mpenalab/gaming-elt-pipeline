import psycopg2
import json
from config import settings

def get_db_connection():
    """Crea y retorna una conexión a la base de datos PostgreSQL."""
    try:
        # ¡Esta línea nos mostrará exactamente si hay caracteres ocultos!
        print(f"🔍 Intentando conectar con: {repr(settings.db_connection_string)}") 
        
        conn = psycopg2.connect(settings.db_connection_string)
        return conn
    except psycopg2.Error as e:
        print(f"❌ Error conectando a la base de datos: {e}")
        raise SystemExit(e)

def load_to_bronze(match_id: str, raw_data: dict):
    """
    Inserta el JSON crudo de la partida en la tabla bronze_match_data.
    Usa la cláusula ON CONFLICT para no duplicar partidas si corremos el script dos veces.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Consulta SQL con upsert (si ya existe, no hace nada para evitar errores)
    query = """
        INSERT INTO bronze_match_data (match_id, raw_data)
        VALUES (%s, %s)
        ON CONFLICT (match_id) DO NOTHING;
    """
    
    try:
        # Convertimos el diccionario de Python a un string JSON válido para PostgreSQL
        cursor.execute(query, (match_id, json.dumps(raw_data)))
        conn.commit()
        
        # Verificamos si realmente insertó una fila nueva
        if cursor.rowcount > 0:
            print(f"💾 Partida {match_id} guardada exitosamente en la Capa Bronce.")
        else:
            print(f"⏩ La partida {match_id} ya existía en la base de datos. Saltando...")
            
    except psycopg2.Error as e:
        print(f"❌ Error insertando datos en PostgreSQL: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def load_to_silver(records: list):
    """
    Inserta una lista de registros aplanados (diccionarios) en la tabla silver_match_players.
    Utiliza executemany para hacer una inserción masiva (bulk insert) muy eficiente.
    """
    if not records:
        print("⚠️ No hay registros para insertar en la Capa Plata.")
        return

    conn = get_db_connection()
    cursor = conn.cursor()
    
    # La consulta SQL usando los nombres de las llaves del diccionario de Python
    query = """
        INSERT INTO silver_match_players (
            match_id, puuid, summoner_name, champion_name, team_position,
            kills, deaths, assists, kda_ratio, win, damage_dealt, gold_earned,
            game_mode, game_version
        ) VALUES (
            %(match_id)s, %(puuid)s, %(summoner_name)s, %(champion_name)s, %(team_position)s,
            %(kills)s, %(deaths)s, %(assists)s, %(kda_ratio)s, %(win)s, %(damage_dealt)s, %(gold_earned)s,
            %(game_mode)s, %(game_version)s
        ) ON CONFLICT (match_id, puuid) DO NOTHING;
    """
    
    try:
        # executemany es magia pura: hace las 10 inserciones en un solo viaje a la base de datos
        cursor.executemany(query, records)
        conn.commit()
        
        # Como ON CONFLICT silencia duplicados, rowcount nos dice cuántos insertó realmente
        print(f"💾 {cursor.rowcount} registros de jugadores guardados en la Capa Plata.")
            
    except psycopg2.Error as e:
        print(f"❌ Error insertando datos en la Capa Plata: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

import os # Asegúrate de que 'os' esté importado al inicio del archivo

def update_gold_layer():
    """
    Ejecuta el script SQL que recalcula las métricas de la Capa Oro.
    """
    print("📈 Actualizando métricas agregadas en la Capa Oro...")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Leemos el archivo SQL que acabamos de crear
        with open("sql/03_init_gold.sql", "r", encoding="utf-8") as file:
            sql_script = file.read()
            
        # Ejecutamos todo el script (Creación + Truncate + Insert)
        cursor.execute(sql_script)
        conn.commit()
        print("🥇 ¡Capa Oro actualizada con éxito!")
            
    except Exception as e:
        print(f"❌ Error construyendo la Capa Oro: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()