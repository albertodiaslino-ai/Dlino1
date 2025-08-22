import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import NoSuchElementException

# ========== CONFIGURAÇÕES ==========
URL_LOGIN = "https://batery-bets.in/"
URL_GAME  = "https://batery-bets.in/"
USERNAME = "albertodiaslino@gmail.com"
PASSWORD = "diaslino18"
CSV_FILE = "historico_live.csv"

# ========== INICIAR CHROME ==========
options = Options()
# options.add_argument("--headless")  # descomente para rodar em segundo plano
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")

driver = webdriver.Chrome(options=options)

# ========== LOGIN ==========
print("Acessando a página de login...")
driver.get(URL_LOGIN)
time.sleep(5)

print("Inserindo credenciais...")
driver.find_element(By.NAME, "username").send_keys(USERNAME)
driver.find_element(By.NAME, "password").send_keys(PASSWORD)
driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
time.sleep(10)

# ========== ACESSAR JOGO ==========
print("Abrindo página do Bac Bo...")
driver.get(URL_GAME)
time.sleep(15)

# ========== PREVENÇÃO SALDO INSUFICIENTE ==========
try:
    print("Verificando alerta de saldo insuficiente...")
    continue_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Continue')]")
    continue_button.click()
    print("Aviso detectado: clique em 'Continue' realizado.")
    time.sleep(5)
except NoSuchElementException:
    print("Nenhum alerta detectado. Continuando normalmente...")

# ========== CAPTURA DO HISTÓRICO ==========
historico = []

print("Captura do histórico em tempo real iniciada...")
try:
    while True:
        history_items = driver.find_elements(By.CSS_SELECTOR, ".your-history-selector")

        for item in history_items:
            resultado = item.text.strip()
            if resultado and resultado not in historico:
                historico.append(resultado)
                print("Novo resultado capturado:", resultado)

        if historico:
            df = pd.DataFrame(historico, columns=["resultado"])
            df.to_csv(CSV_FILE, index=False)
            print(f"Arquivo {CSV_FILE} atualizado com {len(historico)} entradas.")

        time.sleep(5)

except KeyboardInterrupt:
    print("Script interrompido manualmente. O navegador permanecerá aberto.")
    # NÃO fecha o navegador aqui
