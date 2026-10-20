from datetime import datetime
from enum import Enum as PyEnum
from typing import List, Optional
from sqlalchemy import String, Text, Integer, Float, DateTime, ForeignKey, Table, Column, Enum
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.database import Base

# 1. Enumerados
class TipoMidia(str, PyEnum):
    FILME = "filme"
    JOGO = "jogo"
    LIVRO = "livro"
    MUSICA = "musica"

class StatusConsumo(str, PyEnum):
    QUERO_CONSUMIR = "quero_consumir"
    CONSUMINDO = "consumindo"
    CONCLUIDO = "concluido"
    ABANDONADO = "abandonado"

# 2. Tabela associativa entre Mídias e Tags (N:N)
midia_tags = Table(
    "midia_tags",
    Base.metadata,
    Column("midia_id", Integer, ForeignKey("midias.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

# 3. Modelo Tag
class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, unique=True, index=True, nullable=False)

# 4. Modelo Midia
class Midia(Base):
    __tablename__ = "midias"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String, index=True, nullable=False)
    tipo = Column(Enum(TipoMidia), nullable=False)
    capa_url = Column(String, nullable=True)
    descricao = Column(Text, nullable=True)
    api_id = Column(String, unique=True, index=True, nullable=True)

    # Relacionamento com as Tags
    tags = relationship("Tag", secondary=midia_tags, backref="midias")