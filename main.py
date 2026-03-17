from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from scraper.engine import GoogleMapsScraper
import uuid
import json
import asyncio
import logging
import pandas as pd
import os

# Configuração de Logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Google Maps Lead Extractor")

# Pastas estáticas e templates
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse("static/favicon.png")

templates = Jinja2Templates(directory="templates")

# Pasta de exports
EXPORT_DIR = "exports"
if not os.path.exists(EXPORT_DIR):
    os.makedirs(EXPORT_DIR)

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, client_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Cliente conectado: {client_id}")

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Cliente desconectado: {client_id}")

    async def send_personal_message(self, message: dict, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)

manager = ConnectionManager()

@app.get("/", response_class=HTMLResponse)
async def get_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(client_id, websocket)
    try:
        while True:
            # Mantém a conexão aberta e escuta por pings/mensagens se necessário
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(client_id)

async def run_scraping_task(client_id: str, query: str, location: str, max_results: int):
    scraper = GoogleMapsScraper(headless=True)
    results = []
    
    try:
        await manager.send_personal_message({
            "status": "initializing",
            "message": "Iniciando navegador..."
        }, client_id)
        
        if not scraper.init_driver():
            await manager.send_personal_message({
                "status": "error",
                "message": "Erro ao iniciar navegador. Verifique o Chrome/ChromeDriver."
            }, client_id)
            return

        await manager.send_personal_message({
            "status": "searching",
            "message": f"Buscando '{query}' em '{location}'..."
        }, client_id)
        
        # Callback para progresso da busca
        def on_search_progress(progress_data):
            asyncio.run_coroutine_threadsafe(
                manager.send_personal_message({
                    "status": "searching_progress",
                    "data": progress_data
                }, client_id),
                asyncio.get_event_loop()
            )

        links = scraper.search_businesses(query, location, max_results)
        total_links = len(links)
        
        await manager.send_personal_message({
            "status": "extracting",
            "message": f"Links encontrados: {total_links}. Extraindo detalhes...",
            "total": total_links
        }, client_id)

        for i, link in enumerate(links):
            data = scraper.extract_business_info(link)
            if not data:
                continue

            # Calcular Prioridade
            # Alta → sem site + muitas avaliações (> 30)
            # Média → site ruim (qualidade 1)
            # Baixa → site bom (qualidade 2 ou 3)
            prioridade = "Baixa"
            if data['qualidade_site'] == 0 and data['reviews_count'] > 30:
                prioridade = "Alta"
            elif data['qualidade_site'] == 1:
                prioridade = "Média"
            
            # Estrutura final para o CSV conforme solicitado
            final_data = {
                'empresa': data['name'],
                'nicho': data['nicho'],
                'telefone': data['phone'],
                'instagram': data['instagram'],
                'site': data['site'],
                'qualidade_site': data['qualidade_site'],
                'prioridade': prioridade,
                'rating': data['rating'],
                'avaliacoes': data['reviews_count']
            }
            results.append(final_data)
            
            # Enviar progresso de extração
            await manager.send_personal_message({
                "status": "progress",
                "current": i + 1,
                "total": total_links,
                "latest": f"{final_data['empresa']} | {prioridade}",
                "nicho": final_data['nicho']
            }, client_id)
            
            # Pequeno delay para não sobrecarregar o event loop
            await asyncio.sleep(0.1)

        # Salvar resultados
        filename = f"leads_{uuid.uuid4().hex[:8]}.csv"
        filepath = os.path.join(EXPORT_DIR, filename)
        df = pd.DataFrame(results)
        df.to_csv(filepath, index=False)

        await manager.send_personal_message({
            "status": "completed",
            "message": "Extração concluída com sucesso!",
            "download_url": f"/download/{filename}",
            "results_count": len(results)
        }, client_id)

    except Exception as e:
        logger.error(f"Erro na tarefa de scraping: {e}")
        await manager.send_personal_message({
            "status": "error",
            "message": f"Ocorreu um erro inesperado: {str(e)}"
        }, client_id)
    finally:
        scraper.close()

@app.post("/api/start")
async def start_scraping(request: Request, background_tasks: BackgroundTasks):
    data = await request.json()
    client_id = data.get("client_id")
    query = data.get("query")
    location = data.get("location")
    max_results = int(data.get("max_results", 20))
    
    if not client_id or not query or not location:
        return JSONResponse(status_code=400, content={"error": "Dados incompletos"})
    
    background_tasks.add_task(run_scraping_task, client_id, query, location, max_results)
    return {"status": "accepted"}

@app.get("/download/{filename}")
async def download_file(filename: str):
    filepath = os.path.join(EXPORT_DIR, filename)
    if os.path.exists(filepath):
        return FileResponse(path=filepath, filename=filename, media_type='text/csv')
    return JSONResponse(status_code=404, content={"error": "Arquivo não encontrado"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
