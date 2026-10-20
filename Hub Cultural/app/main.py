from fastapi import FastAPI
from app.database import engine, Base
import app.models  # Importa os modelos obrigatoriamente
from app.routers import midias_diario, importacao

app = FastAPI(
    title="Hub Cultural API",
    description="API do Hub Cultural",
    version="1.0.0"
)

@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)

app.include_router(midias_diario.router)
app.include_router(importacao.router)

@app.get("/")
def read_root():
    return {"message": "API a funcionar com sucesso!"}