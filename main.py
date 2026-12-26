import os, time, json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, urlopen

API_KEY = os.environ["API_KEY"]
BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a): pass

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever(), daemon=True).start()

def get_latest():
    req = Request("https://api.lynxmetrics.com/v1/bacbo-live/latest", headers={"x-api-key": API_KEY})
    with urlopen(req, timeout=15) as r:
        return json.load(r)["data"]

def send(text):
    data = json.dumps({"chat_id": CHANNEL_ID, "text": text}).encode()
    req = Request(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", data=data, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=15) as r:
        print(r.read())

def analisar(historico):
    h = [x for x in historico if x != "tie"]
    if len(h) >= 2 and h[-1] == h[-2]:
        return h[-1]
    if h:
        return "banker" if h[-1] == "player" else "player"
    return "banker"

def mandar_sinal(cor):
    nome = "🔴 VERMELHO" if cor == "banker" else "🔵 AZUL"
    send(f"🎲 BAC BO\n\nEntrar no {nome}\n🟡 COBRE EMPATE\n\nMesa: BACBO BRASILEIRO\nRealizar até 2 gale")

greens = 0
loss = 0

def placar():
    total = greens + loss
    perc = int(greens * 100 / total) if total else 0
    return f"\n\n📊 Placar\n✅ Greens: {greens}\n❌ Loss: {loss}\n🎯 Assertividade: {perc}%"

last_id = None
historico = []
sinal = None
gale = 0

while True:
    try:
        d = get_latest()
        if d["id"] != last_id:
            primeiro = last_id is None
            last_id = d["id"]
            resultado = d["outcome"]
            historico.append(resultado)
            historico = historico[-20:]

            if primeiro:
                continue

            if sinal is None:
                sinal = analisar(historico)
                gale = 0
                mandar_sinal(sinal)

            elif resultado == sinal or resultado == "tie":
                greens += 1
                if resultado == "tie":
                    send("✅✅ EMPATE 🟡" + placar())
                elif gale == 0:
                    send("✅✅✅" + placar())
                else:
                    send(f"✅✅ NO GALE {gale}" + placar())
                sinal = analisar(historico)
                gale = 0
                time.sleep(3)
                mandar_sinal(sinal)

            elif gale < 2:
                gale += 1
                send(f"🔄 Indo para Gale {gale}")

            else:
                loss += 1
                send("❌ LOSS" + placar())
                sinal = analisar(historico)
                gale = 0
                time.sleep(3)
                mandar_sinal(sinal)

    except Exception as e:
        print("erro", e)
    time.sleep(10)
