from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas

router = APIRouter(
    prefix="/midias",
    tags=["Mídias e Recomendações"]
)

# 1. Listar todas as mídias importadas
@router.get("/", response_model=List[schemas.MidiaResponse])
def listar_midias(db: Session = Depends(get_db)):
    """Retorna todas as mídias registadas no Hub Cultural (importadas via APIs)."""
    return db.query(models.Midia).all()

# 2. Listar todas as tags criadas automaticamente pelas APIs
@router.get("/tags", response_model=List[schemas.TagResponse])
def listar_tags(db: Session = Depends(get_db)):
    """Retorna todas as tags/géneros criados automaticamente no sistema."""
    return db.query(models.Tag).all()

# 3. Rota de Recomendação Temática Cruzada
@router.get("/recomendacoes/tag/{tag_id}", response_model=List[schemas.MidiaResponse])
def recomendar_por_tag(tag_id: int, db: Session = Depends(get_db)):
    """
    Retorna todas as mídias (filmes, jogos, etc.) associadas a uma determinada Tag/Tema.
    """
    tag = db.query(models.Tag).filter(models.Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag não encontrada no sistema."
        )
    return tag.midias