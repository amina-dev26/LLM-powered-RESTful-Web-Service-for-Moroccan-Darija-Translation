import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from translate_client import translate

HOST, PORT = "127.0.0.1", 5000

PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Test du client Python : Darija Translator</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: "Segoe UI", sans-serif; background: #f2f4f8; margin: 0; padding: 2rem 1rem; color: #1f2937; }
  .card { max-width: 680px; margin: 0 auto; background: #fff; border-radius: 14px; padding: 1.8rem; box-shadow: 0 4px 18px rgba(0,0,0,.08); }
  h1 { margin: 0 0 .3rem; font-size: 1.5rem; }
  .sub { margin: 0 0 1.4rem; color: #6b7280; font-size: .9rem; }
  textarea { width: 100%; padding: .8rem; font-size: 1rem; border: 1px solid #cbd5e1; border-radius: 10px; resize: vertical; font-family: inherit; }
  textarea:focus { outline: 2px solid #2563eb; border-color: transparent; }
  .row { display: flex; gap: .6rem; align-items: center; margin-top: .8rem; }
  button { background: #2563eb; color: #fff; border: 0; border-radius: 10px; padding: .7rem 1.4rem; font-size: 1rem; cursor: pointer; }
  button:hover { background: #1d4ed8; }
  button:disabled { background: #94a3b8; cursor: wait; }
  button.secondary { background: #e5e7eb; color: #111827; padding: .5rem 1rem; font-size: .9rem; }
  #status { color: #6b7280; font-size: .9rem; }
  .box { margin-top: 1.2rem; padding: 1rem 1.2rem; border-radius: 10px; display: none; }
  #result { background: #ecfdf3; border: 1px solid #a7f3d0; }
  #result .text { font-size: 1.6rem; line-height: 1.7; margin-bottom: .6rem; }
  #error { background: #fef2f2; border: 1px solid #fecaca; color: #b91c1c; }
</style>
</head>
<body>
<div class="card">
  <h1>Traducteur Darija</h1>
  <p class="sub">Page de test du client Python (translate_client.py)</p>

  <textarea id="input" rows="5" placeholder="Saisissez un texte à traduire..."></textarea>
  <div class="row">
    <button id="btn">Traduire</button>
    <span id="status"></span>
  </div>

  <div id="result" class="box" dir="rtl">
    <div class="text" id="resultText"></div>
    <button class="secondary" id="copyBtn" dir="ltr">Copier</button>
  </div>
  <div id="error" class="box"></div>
</div>

<script>
  const $ = (id) => document.getElementById(id);

  async function run() {
    $("result").style.display = "none";
    $("error").style.display = "none";
    $("btn").disabled = true;
    $("status").textContent = "Traduction en cours...";
    try {
      const resp = await fetch("/translate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: $("input").value })
      });
      const data = await resp.json();
      if (resp.ok) {
        $("resultText").textContent = data.translation;
        $("result").style.display = "block";
      } else {
        $("error").textContent = data.error;
        $("error").style.display = "block";
      }
    } catch (e) {
      $("error").textContent = "Le serveur de démonstration ne répond pas.";
      $("error").style.display = "block";
    } finally {
      $("btn").disabled = false;
      $("status").textContent = "";
    }
  }

  $("btn").addEventListener("click", run);
  $("input").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) run();
  });
  $("copyBtn").addEventListener("click", async () => {
    await navigator.clipboard.writeText($("resultText").textContent);
    $("copyBtn").textContent = "Copié";
    setTimeout(() => { $("copyBtn").textContent = "Copier"; }, 1200);
  });
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE, "text/html")
        else:
            self._send(404, "Not found", "text/plain")

    def do_POST(self):
        if self.path != "/translate":
            self._send(404, "Not found", "text/plain")
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            text = json.loads(self.rfile.read(length)).get("text", "")
            result = {"translation": translate(text)}
            status = 200
        except RuntimeError as e:  # erreurs du client (400, 401, réseau...)
            result, status = {"error": str(e)}, 502
        except (ValueError, AttributeError):
            result, status = {"error": "Requête invalide"}, 400
        self._send(status, json.dumps(result, ensure_ascii=False), "application/json")


if __name__ == "__main__":
    print(f"Page de test : http://{HOST}:{PORT}  (Ctrl+C pour arrêter)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()