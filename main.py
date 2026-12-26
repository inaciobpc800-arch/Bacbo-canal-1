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

last_id = None
while True:
    try:
        d = get_latest()
        if d["id"] != last_id:
            if last_id is not None:
                p = d["data"]["player"]; b = d["data"]["banker"]
                nome = {"player": "🔵 AZUL", "banker": "🔴 VERMELHO", "tie": "🟡 EMPATE"}[d["outcome"]]
                send(f"{nome}\nAzul {p['score']} {p['dice']} x {b['score']} {b['dice']} Vermelho")
            last_id = d["id"]
    except Exception as e:
        print("erro", e)
    time.sleep(10)
