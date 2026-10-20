from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from app.models import TipoMidia, StatusConsumo

# --- Schemas de Tag ---
class TagBase(BaseModel):
    nome: str

class TagCreate(TagBase):
    pass

class TagResponse(TagBase):
    id: int

    class Config:
        from_attributes = True

# --- Schemas de Mídia ---
class MidiaBase(BaseModel):
    titulo: str
    tipo: TipoMidia
    capa_url: Optional[str] = None
    descricao: Optional[str] = None
    api_id: Optional[str] = None

class MidiaCreate(MidiaBase):
    tag_ids: Optional[List[int]] = []

class MidiaResponse(MidiaBase):
    id: int
    tags: List[TagResponse] = []

    class Config:
        from_attributes = True

# --- Schemas do Diário ---
class DiarioCreate(BaseModel):
    midia_id: int
    status: StatusConsumo = StatusConsumo.QUERO_CONSUMIR
    nota: Optional[float] = Field(None, ge=0.0, le=5.0)  # Nota entre 0 e 5
    resenha: Optional[str] = None

class DiarioResponse(BaseModel):
    id: int
    usuario_id: int
    status: StatusConsumo
    nota: Optional[float]
    resenha: Optional[str]
    data_registro: datetime
    midia: MidiaResponse

    class Config:
        from_attributes = True