import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Midia, TipoMidia

router = APIRouter(prefix="/importar", tags=["Importação"])

# Chaves das APIs
TMDB_API_KEY = "6aaa79288cd6142a82a767f267e6c527"
RAWG_API_KEY = "73f01ef3ef824769822e228724c7b710"
GOOGLE_BOOKS_API_KEY = "AIzaSyCJS98EuEA5xUiwXKgXRAh6L3eQOR6_GY"
LASTFM_API_KEY = "323c77f52880664aa38ca56f14a8fd9c"

@router.post("/filme")
def importar_filme(titulo_filme: str, db: Session = Depends(get_db)):
    url_busca = f"https://api.themoviedb.org/3/search/movie?api_key={TMDB_API_KEY}&query={titulo_filme}"
    response = httpx.get(url_busca)
    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="Erro ao comunicar com a TMDB API")
    
    data = response.json()
    results = data.get("results")
    if not results:
        raise HTTPException(status_code=404, detail="Filme não encontrado no TMDB")
    
    filme_info = results[0]
    api_id = str(filme_info.get("id"))
    
    existente = db.query(Midia).filter(Midia.api_id == api_id, Midia.tipo == TipoMidia.FILME).first()
    if existente:
        return {
            "message": "Filme já importado anteriormente!",
            "id": existente.id,
            "titulo": existente.titulo,
            "capa_url": existente.capa_url,
            "sinopse": existente.descricao
        }
    
    titulo = filme_info.get("title")
    descricao = filme_info.get("overview")
    poster_path = filme_info.get("poster_path")
    capa_url = f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else None
    
    nova_midia = Midia(
        titulo=titulo,
        tipo=TipoMidia.FILME,
        capa_url=capa_url,
        descricao=descricao,
        api_id=api_id
    )
    db.add(nova_midia)
    db.commit()
    db.refresh(nova_midia)
    
    return {
        "message": "Filme importado com sucesso!",
        "id": nova_midia.id,
        "titulo": nova_midia.titulo,
        "capa_url": nova_midia.capa_url,
        "sinopse": nova_midia.descricao
    }

@router.post("/jogo")
def importar_jogo(titulo_jogo: str, db: Session = Depends(get_db)):
    url_busca = f"https://api.rawg.io/api/games?key={RAWG_API_KEY}&search={titulo_jogo}"
    response = httpx.get(url_busca)
    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="Erro ao comunicar com a RAWG API")
    
    data = response.json()
    results = data.get("results")
    if not results:
        raise HTTPException(status_code=404, detail="Jogo não encontrado no RAWG")
    
    jogo_info = results[0]
    api_id = str(jogo_info.get("id"))
    
    existente = db.query(Midia).filter(Midia.api_id == api_id, Midia.tipo == TipoMidia.JOGO).first()
    if existente:
        return {
            "message": "Jogo já importado anteriormente!",
            "id": existente.id,
            "titulo": existente.titulo,
            "capa_url": existente.capa_url,
            "sinopse": existente.descricao
        }
    
    titulo = jogo_info.get("name")
    capa_url = jogo_info.get("background_image")
    descricao = f"Lançamento: {jogo_info.get('released', 'Desconhecido')}"
    
    nova_midia = Midia(
        titulo=titulo,
        tipo=TipoMidia.JOGO,
        capa_url=capa_url,
        descricao=descricao,
        api_id=api_id
    )
    db.add(nova_midia)
    db.commit()
    db.refresh(nova_midia)
    
    return {
        "message": "Jogo importado com sucesso!",
        "id": nova_midia.id,
        "titulo": nova_midia.titulo,
        "capa_url": nova_midia.capa_url,
        "sinopse": nova_midia.descricao
    }

@router.post("/livro")
def importar_livro(titulo_livro: str, db: Session = Depends(get_db)):
    url = f"https://www.googleapis.com/books/v1/volumes?q={titulo_livro}"
    if GOOGLE_BOOKS_API_KEY and GOOGLE_BOOKS_API_KEY != "sua_chave_google_books":
        url += f"&key={GOOGLE_BOOKS_API_KEY}"
    
    headers = {"User-Agent": "HubCulturalApp/1.0"}
    try:
        response = httpx.get(url, headers=headers, timeout=10.0)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro de conexão: {str(e)}")
        
    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="Google Books API retornou um erro")
        
    data = response.json()
    items = data.get("items")
    if not items:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
        
    livro_info = items[0]["volumeInfo"]
    api_id = items[0]["id"]
    
    existente = db.query(Midia).filter(Midia.api_id == api_id, Midia.tipo == TipoMidia.LIVRO).first()
    if existente:
        return {
            "message": "Livro já importado anteriormente!",
            "id": existente.id,
            "titulo": existente.titulo,
            "capa_url": existente.capa_url,
            "sinopse": existente.descricao
        }
        
    titulo = livro_info.get("title", "Título Desconhecido")
    descricao = livro_info.get("description", "Sem descrição disponível.")
    image_links = livro_info.get("imageLinks", {})
    capa_url = image_links.get("thumbnail") or image_links.get("smallThumbnail")
    
    nova_midia = Midia(
        titulo=titulo,
        tipo=TipoMidia.LIVRO,
        capa_url=capa_url,
        descricao=descricao,
        api_id=api_id
    )
    db.add(nova_midia)
    db.commit()
    db.refresh(nova_midia)
    
    return {
        "message": "Livro importado com sucesso!",
        "id": nova_midia.id,
        "titulo": nova_midia.titulo,
        "capa_url": nova_midia.capa_url,
        "sinopse": nova_midia.descricao
    }

@router.post("/musica")
def importar_musica(titulo_musica: str, db: Session = Depends(get_db)):
    url = f"http://ws.audioscrobbler.com/2.0/?method=track.search&track={titulo_musica}&api_key={LASTFM_API_KEY}&format=json"
    response = httpx.get(url)
    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="Erro ao comunicar com a Last.fm API")
        
    data = response.json()
    track_matches = data.get("results", {}).get("trackmatches", {}).get("track", [])
    if not track_matches:
        raise HTTPException(status_code=404, detail="Música não encontrada")
        
    musica_info = track_matches[0]
    titulo = musica_info.get("name")
    artista = musica_info.get("artist")
    api_id = f"{artista}-{titulo}".lower().replace(" ", "-")
    
    existente = db.query(Midia).filter(Midia.api_id == api_id, Midia.tipo == TipoMidia.MUSICA).first()
    if existente:
        return {
            "message": "Música já importada anteriormente!",
            "id": existente.id,
            "titulo": existente.titulo,
            "capa_url": existente.capa_url,
            "sinopse": existente.descricao
        }
        
    descricao = f"Artista: {artista}"
    images = musica_info.get("image", [])
    capa_url = images[-1].get("#text") if images and images[-1].get("#text") else None
    
    nova_midia = Midia(
        titulo=f"{titulo} - {artista}",
        tipo=TipoMidia.MUSICA,
        capa_url=capa_url if capa_url else None,
        descricao=descricao,
        api_id=api_id
    )
    db.add(nova_midia)
    db.commit()
    db.refresh(nova_midia)
    
    return {
        "message": "Música importada com sucesso!",
        "id": nova_midia.id,
        "titulo": nova_midia.titulo,
        "capa_url": nova_midia.capa_url,
        "sinopse": nova_midia.descricao
    }
