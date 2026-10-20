from fastapi import FastAPI
from app.database import engine, Base
import app.models  
from app.routers import midias_diario, importacao
from nicegui import ui

app = FastAPI(
    title="Hub Cultural API",
    description="API do Hub Cultural",
    version="1.0.0"
)

@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)

# Recomendação: Mudar as rotas da API para /api/... para não colidirem com o site visual na raiz (/)
app.include_router(midias_diario.router, prefix="/api")
app.include_router(importacao.router, prefix="/api")

# Se quiser manter uma rota de teste da API, mude para /api-status (como já tinha)
@app.get("/api-status")
def api_status():
    return {"message": "API a funcionar com sucesso!"}


# --- Interface Gráfica com NiceGUI na Raiz (/) ---
@ui.page('/')
def index():
    ui.dark_mode().enable()
    
    with ui.column().classes('w-full items-center p-6 gap-6'):
        ui.label('🎬 Hub Cultural 📚').classes('text-4xl font-bold text-primary')
        ui.label('Gerencie e importe os seus filmes, jogos, livros e músicas num só lugar.').classes('text-subtitle1 text-gray-400')
        
        with ui.card().classes('w-full max-w-xl p-4 gap-4'):
            ui.label('Importar Nova Média').classes('text-lg font-bold')
            
            tipo_select = ui.select(
                options=['filme', 'jogo', 'livro', 'musica'], 
                value='filme', 
                label='Tipo de Mídia'
            ).classes('w-full')
            
            titulo_input = ui.input(label='Título da Média').classes('w-full')
            
            # --- Elementos visuais para exibir a capa e sinopse ---
            resultado_label = ui.label('').classes('text-sm')
            
            with ui.row().classes('w-full gap-4 items-start mt-2') as info_container:
                info_container.set_visibility(False) # Começa oculto
                capa_img = ui.image('').classes('w-32 h-48 object-cover rounded shadow')
                with ui.column().classes('flex-1 gap-2'):
                    titulo_retorno = ui.label('').classes('text-lg font-bold')
                    sinopse_label = ui.label('').classes('text-sm text-gray-300')

            async def executar_importacao():
                termo = titulo_input.value
                tipo = tipo_select.value
                if not termo:
                    resultado_label.text = "Por favor, insira um título!"
                    resultado_label.classes(replace='text-red-400')
                    info_container.set_visibility(False)
                    return
                
                import httpx
                async with httpx.AsyncClient() as client:
                    try:
                        param_nome = f"titulo_{tipo}"
                        response = await client.post(f"http://127.0.0.1:8000/api/importar/{tipo}?{param_nome}={termo}")
                        data = response.json()
                        
                        if response.status_code == 200:
                            resultado_label.text = f"Sucesso: {data.get('message')}"
                            resultado_label.classes(replace='text-green-400')
                            
                            # Atualiza os dados visuais com o que vier da API (ex: capa e sinopse)
                            # Certifique-se de que o seu endpoint de importação retorna 'capa_url' e 'sinopse'
                            capa_url = data.get('capa_url', 'https://via.placeholder.com/150')
                            sinopse = data.get('sinopse', 'Sinopse não disponível.')
                            
                            capa_img.set_source(capa_url)
                            titulo_retorno.text = termo.title()
                            sinopse_label.text = sinopse
                            info_container.set_visibility(True)
                        else:
                            resultado_label.text = f"Erro: {data.get('detail', 'Erro desconhecido')}"
                            resultado_label.classes(replace='text-red-400')
                            info_container.set_visibility(False)
                    except Exception as e:
                        resultado_label.text = f"Erro de conexão: {str(e)}"
                        resultado_label.classes(replace='text-red-400')
                        info_container.set_visibility(False)

            ui.button('Importar Mídia', on_click=executar_importacao).classes('w-full bg-primary text-white')
# Integração oficial do NiceGUI com o FastAPI
# Acopla a interface do NiceGUI ao FastAPI sem argumentos inválidos
ui.run_with(
    app,
    title='Hub Cultural',
    favicon='🎬'
)
