# Google Maps Lead Extractor

Ferramenta local de extração de leads do Google Maps com interface premium.

## Tecnologias
- **Backend:** FastAPI (Python)
- **Scraper:** Selenium
- **Frontend:** Tailwind CSS + WebSockets
- **Exportação:** CSV / Pandas

## Como executar

1. **Ative o ambiente virtual:**
   ```powershell
   .\venv\Scripts\activate
   ```

2. **Instale as dependências (se não tiver feito):**
   ```bash
   pip install -r requirements.txt
   ```

3. **Inicie o servidor:**
   ```bash
   python main.py
   ```

4. **Acesse no navegador:**
   [http://localhost:8000](http://localhost:8000)

## Funcionalidades
- [x] Busca por termo e localização
- [x] Scroll automático para carregar leads
- [x] Extração de Nome, Telefone, Site e Instagram
- [x] Progresso em tempo real via WebSockets
- [x] Download de resultados em CSV
