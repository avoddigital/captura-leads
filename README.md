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



## ORIENTAÇÃO: Classificação de Leads e Scraper Aprimorado
A implementação das novas lógicas de prospecção foi concluída com sucesso.

O que mudou?
1. Extração de Nicho e Avaliações
O scraper agora identifica a categoria da empresa (nicho) diretamente do Google Maps e extrai o número exato de avaliações, corrigindo o problema anterior onde os dados não retornavam.

2. Classificação de Qualidade do Site e Rating
Extração de Rating: Após inspeção técnica do DOM do Google Maps usando ferramentas de navegador, identificamos o seletor .MW4Y7e como o padrão ouro para notas.
Resiliência: Adicionamos uma camada de inteligência que usa Regex para escanear a página em busca do padrão "X,X" caso os seletores falhem.
Qualidade do Site: Implementamos uma heurística técnica:
0: Sem site detectado.
1: Site em rede social (Instagram/Facebook) ou falha técnica.
2: Site funcional (HTTP).
3: Site seguro (HTTPS) e funcional.
3. Sistema de Prioridade
Baseado nas suas regras de negócio:

Alta: Empresas sem site mas com alta popularidade (> 30 avaliações).
Média: Empresas com sites de baixa qualidade (Score 1).
Baixa: Empresas com bons sites (Score 2 ou 3).
Novo Formato de Exportação (CSV)
As colunas agora seguem exatamente o padrão solicitado: empresa | nicho | telefone | instagram | site | qualidade_site | prioridade | rating | avaliacoes

Como Validar
Acesse http://localhost:8000.
Realize uma busca.
Observe os novos logs mostrando o Nicho e a Prioridade em tempo real.
Baixe o CSV e verifique as novas colunas.

