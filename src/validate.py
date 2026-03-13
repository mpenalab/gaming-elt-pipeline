from pydantic import BaseModel, Field
from typing import List, Dict, Any

# ==========================================
# ESQUEMAS DE VALIDACIÓN (Capa Plata)
# ==========================================

class ParticipantSchema(BaseModel):
    """Define exactamente qué datos nos importan de cada jugador."""
    puuid: str
    riotIdGameName: str = Field(default="Desconocido")
    riotIdTagLine: str = Field(default="NA")
    championName: str
    teamPosition: str = Field(default="UNKNOWN")
    kills: int
    deaths: int
    assists: int
    win: bool
    totalDamageDealtToChampions: int
    goldEarned: int
    
    @property
    def kda(self) -> float:
        """Propiedad calculada para obtener el KDA ratio"""
        if self.deaths == 0:
            return float(self.kills + self.assists)
        return round((self.kills + self.assists) / self.deaths, 2)

class MatchInfoSchema(BaseModel):
    """Valida la información general de la partida."""
    gameMode: str
    gameDuration: int
    gameVersion: str
    participants: List[ParticipantSchema]

class RiotMatchSchema(BaseModel):
    """Esquema raíz que engloba todo el JSON que extraemos de la Capa Bronce."""
    metadata: Dict[str, Any]
    info: MatchInfoSchema

def validate_match_data(raw_json: dict) -> RiotMatchSchema:
    """
    Toma un diccionario crudo y lo pasa por el filtro estricto de Pydantic.
    Retorna un objeto validado o lanza una excepción si el JSON está malformado.
    """
    return RiotMatchSchema(**raw_json)