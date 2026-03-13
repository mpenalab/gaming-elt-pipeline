import os
import sys

# 1. Le damos a Python el "GPS" para que encuentre todo lo que está en 'src'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

# 2. Ahora importamos 'db' como si estuviéramos dentro de la carpeta src
from db import get_db_connection

def inicializar_base_datos():
    print("🏗️ Conectando a PostgreSQL para construir las capas Bronce, Plata y Oro...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Rutas relativas a los archivos SQL (¡El orden importa!)
    archivos_sql = [
        "sql/01_init_bronze.sql",
        "sql/02_init_silver.sql",
        "sql/03_init_gold.sql"
    ]
    
    try:
        for archivo in archivos_sql:
            if os.path.exists(archivo):
                with open(archivo, 'r', encoding='utf-8') as f:
                    query = f.read()
                    cursor.execute(query)
                    print(f"✅ Ejecutado con éxito: {archivo}")
            else:
                print(f"⚠️ Advertencia: No se encontró el archivo {archivo}")
                
        conn.commit()
        print("🚀 ¡Todas las tablas de la base de datos están listas!")
    except Exception as e:
        print(f"❌ Error construyendo las tablas: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    inicializar_base_datos()