from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time
import random
import logging
import pandas as pd
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GoogleMapsScraper:
    def __init__(self, headless=True):
        self.options = Options()
        if headless:
            self.options.add_argument('--headless=new') 
        
        self.options.add_argument('--no-sandbox')
        self.options.add_argument('--disable-dev-shm-usage')
        self.options.add_argument('--disable-blink-features=AutomationControlled')
        self.options.add_argument('--start-maximized')
        self.options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36')
        
        # Opcional: Desativar logs de GPU/USB que poluem o console
        self.options.add_experimental_option('excludeSwitches', ['enable-logging'])
        
        self.driver = None
        
    def init_driver(self):
        """Inicializa o WebDriver usando o Selenium Manager nativo"""
        try:
            logger.info("Iniciando Selenium Manager (nativo)...")
            # No Selenium 4.6+, se você não passar o caminho do driver no Service, 
            # o Selenium Manager cuida de tudo automaticamente.
            service = Service()
            self.driver = webdriver.Chrome(service=service, options=self.options)
            
            # Evitar detecção de bot
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("Navegador iniciado com sucesso.")
            return True
        except Exception as e:
            logger.error(f"Erro ao inicializar driver: {e}")
            return False
        
    def search_businesses(self, query, location, max_results=100, on_progress=None):
        """Realiza busca no Google Maps"""
        search_query = f"{query} em {location}"
        search_url = f"https://www.google.com/maps/search/{search_query.replace(' ', '+')}"
        
        logger.info(f"Iniciando busca: {search_url}")
        self.driver.get(search_url)
        
        # Esperar carregar inicial
        time.sleep(5)
        
        business_links = []
        last_count = 0
        
        while len(business_links) < max_results:
            # Scroll na lista lateral
            try:
                # O Google Maps usa um feed rolável para os resultados
                scrollable_div = self.driver.find_element(By.CSS_SELECTOR, 'div[role="feed"]')
                self.driver.execute_script('arguments[0].scrollTop = arguments[0].scrollHeight', scrollable_div)
                time.sleep(2)
                
                # Coletar novos links
                elements = self.driver.find_elements(By.CSS_SELECTOR, 'a[href^="https://www.google.com/maps/place"]')
                new_links = [elem.get_attribute('href') for elem in elements if elem.get_attribute('href') not in business_links]
                business_links.extend(new_links)
                
                if len(business_links) == last_count:
                    # Se não carregou mais nada em dois scrolls, paramos
                    logger.info("Fim dos resultados encontrados.")
                    break
                    
                last_count = len(business_links)
                logger.info(f"Links encontrados: {len(business_links)}/{max_results}")
                
                if on_progress:
                    on_progress({"type": "search_progress", "count": len(business_links), "target": max_results})
                    
            except Exception as e:
                logger.error(f"Erro durante scroll: {e}")
                break
                
        return business_links[:max_results]
    
    def extract_business_info(self, url):
        """Extrai informações detalhadas de um negócio"""
        try:
            self.driver.get(url)
            # Tempo aleatório para parecer humano
            time.sleep(random.uniform(4.0, 6.0))
            
            # --- Extração de Avaliações (Rating) ---
            rating_final = ""
            try:
                # 1. Tentar seletores de classe específicos (mais rápidos)
                for selector in ['span.MW4Y7e', 'span.MW4o7e', 'span.ceXN1c', 'span.ceNzKf']:
                    text = self._get_text(selector, timeout=0.5)
                    if text:
                        # Valida se tem padrão de número
                        m = re.search(r'(\d[.,]\d)', text)
                        if m:
                            rating_final = m.group(1).replace(',', '.')
                            logger.info(f"DEBUG: Rating encontrado via seletor {selector}: {rating_final}")
                            break

                # 2. Se não achou, tentar ARIA labels (iterando para achar o que tem número)
                if not rating_final:
                    aria_elements = self.driver.find_elements(By.CSS_SELECTOR, 'span[aria-label*="estrelas"], span[aria-label*="stars"]')
                    for el in aria_elements:
                        label = el.get_attribute('aria-label')
                        if label:
                            m = re.search(r'(\d[.,]\d)', label)
                            if m:
                                rating_final = m.group(1).replace(',', '.')
                                logger.info(f"DEBUG: Rating encontrado via aria-label: {rating_final}")
                                break

                # 3. Fallback: Regex no HTML completo (sidebar area)
                if not rating_final:
                    page_content = self.driver.page_source
                    matches = re.findall(r'(\d[.,]\d)(?:/5| estrelas| de 5)', page_content)
                    if matches:
                        rating_final = matches[0].replace(',', '.')
                        logger.info(f"DEBUG: Rating encontrado via HTML Regex: {rating_final}")

                # 4. Fallback extremo: qualquer número X.X perto do topo
                if not rating_final:
                    matches = re.findall(r'(\d[.,]\d)', self.driver.page_source[:5000]) # Primeiros 5k chars
                    if matches:
                        # Pega o primeiro que parece uma nota (entre 1 e 5)
                        for m in matches:
                            val = float(m.replace(',', '.'))
                            if 1.0 <= val <= 5.0:
                                rating_final = str(val)
                                logger.info(f"DEBUG: Rating fallback extremo: {rating_final}")
                                break
            except Exception as e:
                logger.error(f"Erro na extração de rating: {e}")

            # Tentativa de reviews_text
            reviews_text = self._get_text('span[aria-label*="avaliações"]', timeout=1)
            if not reviews_text:
                reviews_text = self._get_text('span.RDApEe', timeout=1)
            if not reviews_text:
                # Tentar encontrar pelo texto que contém "avaliações" ou "votos"
                try:
                    btns = self.driver.find_elements(By.TAG_NAME, "button")
                    for btn in btns:
                        txt = btn.text
                        if txt and ("avaliações" in txt.lower() or "votos" in txt.lower()):
                            reviews_count_match = re.search(r'(\d+)', txt.replace('.', '').replace(',', ''))
                            if reviews_count_match:
                                reviews_text = reviews_count_match.group(1)
                                break
                except: pass

            # Limpar número de avaliações
            reviews_count = 0
            if reviews_text:
                try:
                    # Remove tudo que não é dígito
                    nums = ''.join(filter(str.isdigit, reviews_text))
                    reviews_count = int(nums) if nums else 0
                except:
                    reviews_count = 0

            website = self._get_attribute('a[data-item-id="authority"]', 'href')
            
            data = {
                'url': url,
                'name': self._get_text('h1.DUwDvf'),
                'nicho': self._get_text('button.DkEaL', timeout=2) or self._get_text('div.fontBodyMedium button', timeout=2),
                'phone': self._get_text('button[data-item-id^="phone"]', timeout=2),
                'site': website,
                'rating': rating_final,
                'reviews_count': reviews_count,
                'address': self._get_text('button[data-item-id="address"]', timeout=2)
            }
            
            # Qualidade do Site
            data['qualidade_site'] = self._analyze_site_quality(website)
            
            # Instagram
            data['instagram'] = self._find_instagram_in_sidebar()
            
            return data
        except Exception as e:
            logger.error(f"Erro ao extrair {url}: {e}")
            return None

    def _analyze_site_quality(self, url):
        """Classifica a qualidade do site (0 a 3)"""
        if not url:
            return 0
        
        # Site presente, vamos testar o carregamento rápido
        if "instagram.com" in url or "facebook.com" in url:
            return 1 # Apenas rede social, não é um site próprio robusto
            
        try:
            # Tenta carregar o site para ver se é rápido/seguro
            # Usamos o próprio driver atual ou um novo request leve
            # Para não pesar a extração, vamos usar apenas heurística de URL por enquanto
            if url.startswith('https'):
                return 3 # Bom (Seguro)
            return 2 # Ok (Não Seguro)
        except:
            return 1 # Ruim (Falhou ao carregar)

    def _get_text(self, selector, timeout=5):
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
            return element.text.strip()
        except:
            return None

    def _get_attribute(self, selector, attr):
        try:
            element = self.driver.find_element(By.CSS_SELECTOR, selector)
            return element.get_attribute(attr)
        except:
            return None

    def _find_instagram_in_sidebar(self):
        """Tenta achar link do Instagram na própria barra lateral do Google Maps"""
        try:
            links = self.driver.find_elements(By.CSS_SELECTOR, 'a[href*="instagram.com"]')
            if links:
                return links[0].get_attribute('href')
            return None
        except:
            return None

    def close(self):
        if self.driver:
            self.driver.quit()
