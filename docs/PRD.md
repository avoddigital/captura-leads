# Product Requirements Document (PRD)
# Google Maps Lead Extractor

**Versão:** 1.0  
**Data:** 16 de março de 2026  
**Autor:** Avod Digital  
**Status:** Draft

---

## 1. Visão Geral do Produto

### 1.1 Resumo Executivo
Aplicativo web desenvolvido em Python para uso pessoal e local, que automatiza a extração de informações de empresas do Google Maps (nome, telefone, site, Instagram e avaliações), sem custos de infraestrutura.

### 1.2 Objetivos do Produto
- Automatizar a coleta de dados de empresas no Google Maps
- Executar 100% localmente no seu computador (sem custos mensais)
- Extrair: nome, telefone, website, Instagram e avaliações
- Exportar dados em CSV/Excel para uso imediato
- Interface web simples acessível via navegador (localhost)

### 1.3 Problema a Resolver
Coletar manualmente informações de contato de empresas no Google Maps é extremamente demorado. Você precisa de uma ferramenta pessoal que faça isso automaticamente, sem pagar mensalidades.

### 1.4 Proposta de Valor
Ferramenta gratuita e local que extrai centenas de leads do Google Maps em minutos, rodando no seu próprio computador, sem nenhum custo recorrente.

---

## 2. Especificações Técnicas

### 2.1 Stack Tecnológico

#### Backend
- **Linguagem:** Python 3.9+
- **Framework Web:** FastAPI (Assíncrono)
- **Automação de Browser:** Selenium WebDriver
- **Driver:** ChromeDriver (headless mode)
- **Parsing:** BeautifulSoup4, lxml
- **Gerenciamento de Dados:** Pandas

#### Frontend
- **Framework:** HTML5, CSS3, JavaScript (Vanilla ou Alpine.js)
- **UI Components:** Tailwind CSS (Prêmio/Glassmorphism)
- **Comunicação:** WebSockets (para progresso em real-time) e Fetch API

#### Armazenamento
- **Banco de Dados:** SQLite (inicial) ou PostgreSQL (produção)
- **Cache:** Redis (opcional)

#### Deployment
- **Ambiente:** Execução local (Windows/Linux/Mac)
- **Interface:** Navegador web (localhost:8000)
- **Armazenamento:** Arquivos locais (SQLite + CSV/Excel)

### 2.2 Arquitetura do Sistema

```
┌─────────────────┐
│   Frontend      │
│   (HTML/JS)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  API REST       │
│  (FastAPI)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Scraper Engine │
│  (Selenium)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Data Storage   │
│  (SQLite/CSV)   │
└─────────────────┘
```

---

## 3. Funcionalidades Principais

### 3.1 MVP - Funcionalidades Essenciais

#### F1: Busca por Palavra-Chave e Localização
**Descrição:** Permitir que o usuário insira termo de busca e localização

**Entrada:**
- Campo de texto: termo de busca (ex: "restaurantes", "academias")
- Campo de texto: localização (ex: "São Paulo, SP", "Campinas, Brasil")
- Campo numérico: quantidade de resultados (1-500)

**Processamento:**
1. Validar inputs
2. Construir URL de busca do Google Maps
3. Inicializar navegador headless
4. Realizar busca automatizada

**Saída:**
- Confirmação de início da extração
- Barra de progresso em tempo real via WebSockets

---

#### F2: Extração Automatizada de Dados
**Descrição:** Coletar automaticamente informações das empresas

**Dados Extraídos:**
- ✅ Nome da empresa
- ✅ Telefone (quando disponível)
- ✅ Website (quando disponível)
- ✅ Instagram (quando disponível)
- ✅ Avaliação (estrelas)
- ✅ Número de avaliações

**Técnicas de Extração:**
```python
# Pseudocódigo
def extract_business_data(driver, url):
    driver.get(url)
    wait_for_load()
    
    data = {
        'name': find_element('.business-name').text,
        'phone': find_element('[data-item-id="phone"]').text,
        'website': find_element('[data-item-id="authority"]').href,
        'instagram': find_instagram_link(),  # Buscar em links sociais
        'rating': find_element('.star-rating').text,
        'reviews_count': find_element('.reviews-count').text
    }
    
    return data
```

---

#### F3: Tratamento de Dados e Anti-Duplicação
**Descrição:** Limpar e estruturar dados coletados

**Processamento:**
- Remover duplicatas (baseado em nome + endereço)
- Formatar números de telefone (padrão brasileiro)
- Validar URLs de websites
- Normalizar endereços
- Tratar campos vazios/nulos

---

#### F4: Exportação de Dados
**Descrição:** Permitir download dos dados em múltiplos formatos

**Formatos Suportados:**
- CSV (padrão)
- Excel (.xlsx)
- JSON
- Google Sheets (integração futura)

**Campos no Export:**
```csv
nome,telefone,website,instagram,avaliacao,num_avaliacoes
```

---

#### F5: Interface de Usuário
**Descrição:** Dashboard web intuitivo

**Páginas:**

1. **Página Inicial**
   - Formulário de busca
   - Botão "Iniciar Extração"
   - Histórico de buscas recentes

2. **Página de Progresso**
   - Barra de progresso animada
   - Contador de empresas extraídas
   - Estimativa de tempo restante
   - Botão de cancelar

3. **Página de Resultados**
   - Tabela com dados extraídos
   - Filtros (categoria, avaliação, etc.)
   - Botões de exportação
   - Opção de nova busca

---

### 3.2 Funcionalidades Futuras (Post-MVP)

#### F6: Filtros Avançados
- Filtrar por avaliação mínima
- Filtrar por presença de website
- Filtrar por horário de funcionamento
- Excluir categorias específicas

#### F7: Enriquecimento de Dados
- Verificação de email (via ferramentas de hunter)
- Dados de redes sociais
- Informações de CNPJ

#### F8: Automação e Agendamento
- Agendar extrações periódicas
- Alertas de novos negócios
- Exportação automática para CRM

#### F9: Analytics
- Dashboard com métricas
- Análise de concorrência
- Mapa de calor de negócios

---

## 4. Requisitos Não-Funcionais

### 4.1 Performance
- Extrair 100 empresas em < 5 minutos
- Suportar até 500 resultados por busca
- Timeout máximo de 30 segundos por empresa

### 4.2 Usabilidade
- Interface responsiva (mobile-friendly)
- Tempo de aprendizado < 5 minutos
- Máximo de 3 cliques para exportar dados

### 4.3 Confiabilidade
- Taxa de sucesso de extração > 95%
- Tratamento de erros robusto
- Retry automático em falhas temporárias

### 4.4 Escalabilidade
- Suportar 10 usuários simultâneos (MVP)
- Fila de processamento para múltiplas requisições

### 4.5 Segurança
- Rate limiting (evitar bloqueio do Google)
- User-agent rotation
- Delays aleatórios entre requisições (1-3 segundos)
- Respeitar robots.txt (dentro do possível)

### 4.6 Compliance
- Respeitar LGPD (dados públicos apenas)
- Termos de uso claros
- Não coletar dados sensíveis

---

## 5. Implementação Técnica Detalhada

### 5.1 Estrutura do Projeto (Versão Local Simplificada)

```
captura-leads/
├── main.py               # Aplicação FastAPI principal
├── scraper/              # Módulo de scraping Selenium
│   ├── __init__.py
│   └── engine.py         # Lógica do motor Scraper
├── models/               # Modelos de dados e Schemas
├── templates/
│   └── index.html        # Página principal (Tailwind CSS)
├── static/
│   ├── css/              # Estilos Tailwind (compilados)
│   └── js/               # JavaScript (WebSocket client)
├── exports/              # Pasta para arquivos exportados
├── requirements.txt      # Dependências Python
└── README.md             # Instruções de uso
```

**Estrutura minimalista para rodar localmente sem complexidade!**

### 5.2 Core Scraper Implementation

```python
# app/scraper.py

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import random

class GoogleMapsScraper:
    def __init__(self, headless=True):
        self.options = Options()
        if headless:
            self.options.add_argument('--headless')
        self.options.add_argument('--no-sandbox')
        self.options.add_argument('--disable-dev-shm-usage')
        self.options.add_argument('--disable-blink-features=AutomationControlled')
        self.options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        self.driver = None
        
    def init_driver(self):
        """Inicializa o WebDriver - ChromeDriver baixado automaticamente!"""
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=self.options)
        self.driver.implicitly_wait(10)
        
    def search_businesses(self, query, location, max_results=100):
        """Realiza busca no Google Maps"""
        search_url = f"https://www.google.com/maps/search/{query}+{location}"
        self.driver.get(search_url)
        time.sleep(3)  # Aguardar carregamento
        
        # Scroll para carregar mais resultados
        self._scroll_results(max_results)
        
        # Coletar links dos negócios
        business_links = self._get_business_links()
        
        return business_links[:max_results]
    
    def _scroll_results(self, target_count):
        """Scroll na lista de resultados"""
        scrollable_div = self.driver.find_element(
            By.CSS_SELECTOR, 
            'div[role="feed"]'
        )
        
        last_height = 0
        while True:
            # Scroll
            self.driver.execute_script(
                'arguments[0].scrollTop = arguments[0].scrollHeight', 
                scrollable_div
            )
            time.sleep(random.uniform(1, 2))
            
            new_height = self.driver.execute_script(
                'return arguments[0].scrollHeight', 
                scrollable_div
            )
            
            if new_height == last_height:
                break
            last_height = new_height
            
            # Verificar quantidade
            current_results = len(self.driver.find_elements(
                By.CSS_SELECTOR, 
                'a[href^="https://www.google.com/maps/place"]'
            ))
            
            if current_results >= target_count:
                break
    
    def _get_business_links(self):
        """Extrai links dos negócios"""
        elements = self.driver.find_elements(
            By.CSS_SELECTOR,
            'a[href^="https://www.google.com/maps/place"]'
        )
        return [elem.get_attribute('href') for elem in elements]
    
    def extract_business_info(self, url):
        """Extrai informações de um negócio"""
        self.driver.get(url)
        time.sleep(random.uniform(2, 4))
        
        data = {
            'url': url,
            'name': self._safe_extract('h1.DUwDvf'),
            'phone': self._safe_extract('button[data-item-id^="phone"]'),
            'website': self._safe_extract_href('a[data-item-id="authority"]'),
            'instagram': self._extract_instagram(),
            'rating': self._safe_extract('span.ceNzKf'),
            'reviews_count': self._safe_extract('span.RDApEe'),
        }
        
        return data
    
    def _extract_instagram(self):
        """Extrai link do Instagram das redes sociais"""
        try:
            # Procurar por todos os links na seção de informações
            links = self.driver.find_elements(By.CSS_SELECTOR, 'a[href*="instagram.com"]')
            if links:
                instagram_url = links[0].get_attribute('href')
                # Extrair apenas o username
                if 'instagram.com/' in instagram_url:
                    username = instagram_url.split('instagram.com/')[-1].strip('/')
                    return f"@{username}"
            return None
        except:
            return None
    
    def _safe_extract(self, selector):
        """Extração segura de texto"""
        try:
            element = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
            return element.text.strip()
        except:
            return None
    
    def _safe_extract_href(self, selector):
        """Extração segura de href"""
        try:
            element = self.driver.find_element(By.CSS_SELECTOR, selector)
            return element.get_attribute('href')
        except:
            return None
    
    def close(self):
        """Fecha o driver"""
        if self.driver:
            self.driver.quit()
```

### 5.3 API Endpoints (FastAPI + WebSockets)

```python
# main.py

from fastapi import FastAPI, WebSocket, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from scraper.engine import GoogleMapsScraper
import uuid

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Gerenciador de conexões WebSocket
class ConnectionManager:
    def __init__(self):
        self.active_connections = {}

    async def connect(self, client_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]

    async def send_progress(self, client_id: str, message: dict):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)

manager = ConnectionManager()

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(client_id, websocket)
    try:
        while True:
            await websocket.receive_text() # Manter conexão viva
    except:
        manager.disconnect(client_id)

@app.post("/api/start-scraping")
async def start_scraping(data: dict, background_tasks: BackgroundTasks):
    client_id = data.get('client_id')
    query = data.get('query')
    location = data.get('location')
    
    # Inicia scraping em background
    background_tasks.add_task(run_extraction, client_id, query, location)
    
    return {"status": "started", "client_id": client_id}

async def run_extraction(client_id, query, location):
    # Lógica que envia updates via manager.send_progress(client_id, {...})
    pass
```

---

## 6. Interface de Usuário (UI/UX)

### 6.1 Wireframes

```
┌─────────────────────────────────────────┐
│  Google Maps Lead Extractor            │
├─────────────────────────────────────────┤
│                                         │
│  Buscar Empresas                        │
│  ┌─────────────────────────────────┐   │
│  │ O que procurar?                 │   │
│  │ ex: restaurantes, academias     │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │ Onde?                           │   │
│  │ ex: São Paulo, SP               │   │
│  └─────────────────────────────────┘   │
│                                         │
│  Quantos resultados? [100] ▼           │
│                                         │
│  [ Iniciar Extração ]                  │
│                                         │
│  ─────────────────────────────────────  │
│  Buscas Recentes:                       │
│  • Academias em Campinas (150 leads)   │
│  • Restaurantes em SP (200 leads)      │
└─────────────────────────────────────────┘
```

### 6.2 Fluxo do Usuário

```
1. Usuário acessa homepage
   ↓
2. Preenche formulário de busca
   ↓
3. Clica em "Iniciar Extração"
   ↓
4. Vê barra de progresso em tempo real
   ↓
5. Recebe notificação de conclusão
   ↓
6. Visualiza resultados em tabela
   ↓
7. Aplica filtros (opcional)
   ↓
8. Exporta dados (CSV/Excel)
```

---

## 7. Cronograma de Desenvolvimento (Uso Pessoal)

### Semana 1-2: Setup e Scraper Core
- [ ] Instalar Python, ChromeDriver e dependências
- [ ] Implementar scraper básico (Selenium)
- [ ] Testar extração dos 6 dados: nome, telefone, site, Instagram, avaliação
- [ ] Criar sistema de exportação CSV

### Semana 3-4: Interface Simples
- [ ] Criar interface HTML básica
- [ ] Formulário de busca funcional
- [ ] Barra de progresso
- [ ] Botão de download CSV/Excel

### Semana 5: Testes e Refinamentos
- [ ] Testar com diferentes tipos de negócios
- [ ] Corrigir bugs
- [ ] Otimizar velocidade
- [ ] Documentação básica de uso

**Total: 5 semanas (trabalhando algumas horas por semana)**

---

## 8. Métricas de Sucesso

### KPIs Técnicos
- Taxa de sucesso de extração: > 95%
- Tempo médio de extração: < 3s por empresa
- Uptime: > 99%

### KPIs de Negócio
- Usuários ativos mensais: 100+ (6 meses)
- Leads extraídos por mês: 10.000+
- NPS: > 50

---

## 9. Riscos e Mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Bloqueio pelo Google | Alto | Média | User-agent rotation, delays, proxies |
| Mudança na estrutura HTML | Alto | Alta | Selectors flexíveis, testes frequentes |
| Performance lenta | Médio | Média | Headless mode, otimização de queries |
| Dados incompletos | Médio | Alta | Validação robusta, fallbacks |

---

## 10. Custos Estimados

### Desenvolvimento
- Horas de desenvolvimento: 40-60h (desenvolvimento próprio)
- **Custo total: R$ 0** (desenvolvimento próprio)

### Infraestrutura
- **Custo mensal: R$ 0** ✅
- Execução 100% local (seu próprio computador)
- Sem necessidade de servidores cloud
- Sem custos de ChromeDriver (incluído gratuitamente)
- Armazenamento local (gratuito)

### Requisitos de Hardware (Computador Local)
- Processador: i5 ou equivalente (mínimo)
- RAM: 8GB (recomendado 16GB para melhor performance)
- Espaço em disco: 2GB livres
- Internet: Conexão estável

**Investimento total: R$ 0** 🎉

---

## 11. Documentação Técnica

### 11.1 Instalação Local (Seu Computador)

```bash
# 1. Instalar Python (se não tiver)
# Baixe em: https://www.python.org/downloads/
# Versão recomendada: Python 3.9 ou superior

# 2. Criar pasta do projeto
mkdir google-maps-scraper
cd google-maps-scraper

# 3. Criar ambiente virtual
python -m venv venv

# 4. Ativar ambiente virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 5. Instalar dependências
pip install flask selenium pandas openpyxl webdriver-manager

# 6. Criar arquivo principal (copiar código do PRD)
# Criar: app.py, scraper.py, templates/index.html

# 7. Executar aplicação
python app.py

# 8. Acessar no navegador
# http://localhost:5000
```

**Nota:** O ChromeDriver será baixado automaticamente usando `webdriver-manager`!

### 11.2 Configuração

```python
# config.py (Opcional - configurações básicas)

import os

class Config:
    # Pasta para exportações
    EXPORT_FOLDER = './exports'
    
    # Limites
    MAX_RESULTS_LIMIT = 500
    
    # Delay entre requisições (em segundos)
    MIN_DELAY = 1
    MAX_DELAY = 3
    
    # Modo headless (True = sem abrir navegador visível)
    HEADLESS_MODE = True

# Criar pasta de exports se não existir
os.makedirs(Config.EXPORT_FOLDER, exist_ok=True)
```

### 11.3 requirements.txt (Versão Simplificada)

```
flask==3.0.0
selenium==4.16.0
pandas==2.1.4
openpyxl==3.1.2
webdriver-manager==4.0.1
```

**Instalação rápida:**
```bash
pip install flask selenium pandas openpyxl webdriver-manager
```

---

## 12. Considerações Legais e Éticas

### 12.1 Termos de Uso
- Coletar apenas dados publicamente disponíveis
- Não armazenar dados sensíveis
- Respeitar rate limits
- Uso exclusivo para fins comerciais legítimos

### 12.2 LGPD Compliance
- Dados públicos (não há consentimento necessário)
- Não coletar CPF, emails pessoais
- Permitir exclusão de dados mediante solicitação

### 12.3 Google Terms of Service
- Não violar ToS do Google Maps
- Implementar delays e respeitar robots.txt
- Não sobrecarregar servidores

---

## 13. Roadmap Futuro

### Q2 2026
- [ ] Integração com CRMs (HubSpot, Salesforce)
- [ ] API pública para desenvolvedores
- [ ] Chrome Extension

### Q3 2026
- [ ] Machine Learning para classificação de leads
- [ ] Enriquecimento automático de dados
- [ ] Multi-idioma

### Q4 2026
- [ ] Mobile app (iOS/Android)
- [ ] Marketplace de templates de busca
- [ ] White-label para agências

---

## 14. Conclusão

Este PRD define um MVP funcional para extração automatizada de leads do Google Maps. O foco está em criar uma ferramenta simples, eficaz e escalável que resolva o problema de prospecção manual de forma ética e sustentável.

**Próximos Passos:**
1. Aprovação do PRD
2. Setup do ambiente de desenvolvimento
3. Sprint 1 - Desenvolvimento do core scraper
4. Testes iniciais e validação

---

**Aprovações:**

- [ ] Product Owner
- [ ] Tech Lead
- [ ] Design Lead
- [ ] Legal/Compliance

**Histórico de Versões:**

| Versão | Data | Autor | Mudanças |
|--------|------|-------|----------|
| 1.0 | 16/03/2026 | Product Team | Versão inicial |
