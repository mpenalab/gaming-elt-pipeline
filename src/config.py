import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

# Cargar las variables del archivo .env oculto a la memoria del sistema
load_dotenv()

class AppConfig(BaseModel):
    """
    Clase central de configuración. 
    Pydantic validará automáticamente que los tipos de datos sean correctos.
    """
    # Configuración de PostgreSQL
    db_host: str = Field(default_factory=lambda: os.getenv("DB_HOST", "localhost"))
    db_port: int = Field(default_factory=lambda: int(os.getenv("DB_PORT", 5432)))
    db_user: str = Field(default_factory=lambda: os.getenv("DB_USER", "postgres"))
    db_password: str = Field(default_factory=lambda: os.getenv("DB_PASSWORD", ""))
    db_name: str = Field(default_factory=lambda: os.getenv("DB_NAME", "gaming_analytics"))
    
    # Configuración de la API de Riot Games
    api_base_url: str = Field(default_factory=lambda: os.getenv("API_BASE_URL", ""))
    riot_api_key: str = Field(default_factory=lambda: os.getenv("RIOT_API_KEY", ""))

    @property
    def db_connection_string(self) -> str:
        """Genera el string de conexión (DSN) para psycopg2"""
        return f"dbname={self.db_name} user={self.db_user} password={self.db_password} host={self.db_host} port={self.db_port}"

# ==========================================
# INICIALIZACIÓN Y VALIDACIÓN ESTRICTA (Fail Fast)
# ==========================================
try:
    # Instanciamos la configuración. Si falta algo vital, Pydantic lanzará un error.
    settings = AppConfig()
    
    # Validación manual de seguridad
    if not settings.riot_api_key or "tu-llave" in settings.riot_api_key:
        raise ValueError("CRÍTICO: No has configurado una RIOT_API_KEY válida en tu archivo .env")
        
    if not settings.db_password or "tu_contrasena" in settings.db_password:
        raise ValueError("CRÍTICO: No has configurado la contraseña de base de datos en tu archivo .env")

except ValidationError as e:
    print("❌ Error de validación en las variables de entorno:")
    print(e)
    exit(1) # Detenemos la ejecución inmediatamente
except ValueError as e:
    print(f"❌ {e}")
    exit(1)