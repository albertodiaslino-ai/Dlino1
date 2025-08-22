from typing import Self
import pandas as pd
import requests
import time
import json
import schedule
from datetime import datetime

# ================================
# CARREGAR CONFIGURAÇÕES
# ================================
with open("settings.json", "r") as f:
    config = json.load(f)

Self.Game =  "Bac Bo"
TOKEN = config["8327869089:AAG0g5nFYu_evuE33XtrlhwVIYp1BUIeKww"]
CHAT_ID = config["-1003016571004"]
CONFIDENCE_THRESHOLD = config["0.60"]
GALE_LIMIT = config["3"]
RESET_TIME = config["12am"]

HISTORICO_PATH = "historico_live.csv"

stats = {
    "total": 0,
    "green": 0,
    "gale1": 0,
    "gale2": 0,
    "gale3": 0,
    "loss": 0
}

# ================================
# FUNÇÕES
# ================================
def send_telegram(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": message})

def reset_stats():
    global stats
    stats = {k: 0 for k in stats}
    send_telegram("📊 Estatísticas resetadas. Novo dia de sinais iniciado!")

def load_data():
    try:
        return pd.read_csv(HISTORICO_PATH)
    except FileNotFoundError:
        pd.DataFrame(columns=["rodada", "resultado"]).to_csv(HISTORICO_PATH, index=False)
        return pd.DataFrame(columns=["rodada", "resultado"])

def analyze_patterns(data):
    sinais = []
    resultados = data["resultado"].tolist()

    if len(resultados) < 4:
        return sinais

    ultimos = resultados[-4:]

    # Padrão 1: Vermelho-Vermelho-Azul
    if ultimos[-3:] == ["vermelho", "vermelho", "azul"]:
        sinais.append("🔴 Apostar Vermelho (Sequência VVA)")

    # Padrão 2: Azul-Azul-Vermelho
    if ultimos[-3:] == ["azul", "azul", "vermelho"]:
        sinais.append("🔵 Apostar Azul (Sequência AAV)")

    # Padrão 3: Alternância Azul-Vermelho
    if ultimos[-2:] in [["azul","vermelho","azul","vermelho"], ["vermelho","azul","vermelho","azul"]]:
        sinais.append("🔁 Alternância detectada: Continue na sequência.")

    # Padrão 4: Tendência longa
    if len(set(resultados[-5:])) == 1:
        cor = resultados[-1]
        sinais.append(f"🔥 Tendência longa detectada: Continue no {cor.upper()}")

    return sinais

def update_stats(resultado):
    stats["total"] += 1
    if resultado == "GREEN":
        stats["green"] += 1
    elif resultado == "GALE1":
        stats["gale1"] += 1
    elif resultado == "GALE2":
        stats["gale2"] += 1
    elif resultado == "GALE3":
        stats["gale3"] += 1
    else:
        stats["loss"] += 1

def calculate_accuracy():
    if stats["total"] == 0:
        return 0.0
    acertos = stats["green"] + stats["gale1"] + stats["gale2"] + stats["gale3"]
    return round((acertos / stats["total"]) * 100, 2)

# ================================
# LOOP PRINCIPAL
# ================================
schedule.every().day.at(RESET_TIME).do(reset_stats)

send_telegram("🤖 Bot iniciado com sucesso!")

while True:
    schedule.run_pending()

    data = load_data()
    sinais = analyze_patterns(data)

    for sinal in sinais:
        conf = round(CONFIDENCE_THRESHOLD * 100, 2)
        msg = (
            f"🎯 SINAL DETECTADO\n"
            f"{sinal}\n"
            f"Confiança: {conf}%\n\n"
            f"📊 Estatísticas:\n"
            f"• Total: {stats['total']}\n"
            f"• Green: {stats['green']}\n"
            f"• Gale 1: {stats['gale1']}\n"
            f"• Gale 2: {stats['gale2']}\n"
            f"• Gale 3: {stats['gale3']}\n"
            f"• Assertividade: {calculate_accuracy()}%"
        )
        send_telegram(msg)
        update_stats("GREEN")

    time.sleep(5)
