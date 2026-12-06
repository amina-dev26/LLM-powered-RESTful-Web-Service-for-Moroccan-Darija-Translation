import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from translate_client import translate

HOST, PORT = "127.0.0.1", 5000
MAX_LENGTH = 5000

PAGE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Darija Translator | Client Python</title>
<style>
  :root {
    --blue: #3776ab;
    --blue-dark: #1f4e79;
    --blue-deep: #16324f;
    --yellow: #ffd43b;
    --yellow-hover: #f5c518;
    --bg: #f4f7fb;
    --card: #ffffff;
    --text: #1b2a3a;
    --muted: #64748b;
    --border: #d5deea;
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body { margin: 0; background: var(--bg); color: var(--text); font-family: "Segoe UI", system-ui, sans-serif; line-height: 1.6; }
  a { color: inherit; text-decoration: none; }
  .container { max-width: 1000px; margin: 0 auto; padding: 0 1.2rem; }

  header.nav { position: sticky; top: 0; z-index: 10; background: var(--blue-deep); color: #fff; box-shadow: 0 2px 10px rgba(0,0,0,.15); }
  .nav .container { display: flex; align-items: center; justify-content: space-between; height: 64px; }
  .logo { font-weight: 700; font-size: 1.1rem; }
  .logo span { color: var(--yellow); }
  .nav ul { display: flex; gap: 1.6rem; list-style: none; margin: 0; padding: 0; }
  .nav ul a { color: #cbd9e8; font-size: .95rem; }
  .nav ul a:hover { color: var(--yellow); }
  .badge { background: var(--yellow); color: var(--blue-deep); padding: .15rem .8rem; border-radius: 999px; font-size: .8rem; font-weight: 700; }

  .hero { background: linear-gradient(135deg, var(--blue-dark), var(--blue)); color: #fff; text-align: center; padding: 4.5rem 1.2rem 5rem; }
  .hero h1 { margin: 0 0 1rem; font-size: clamp(2rem, 6vw, 3.2rem); line-height: 1.15; }
  .hero h1 em { font-style: normal; color: var(--yellow); }
  .hero p { max-width: 620px; margin: 0 auto 2rem; color: #dbe7f3; font-size: 1.1rem; }

  .btn { display: inline-block; border: 0; cursor: pointer; background: var(--yellow); color: var(--blue-deep); font: inherit; font-weight: 700; padding: .8rem 1.6rem; border-radius: 10px; }
  .btn:hover { background: var(--yellow-hover); }
  .btn:disabled { background: #cbd5e1; cursor: wait; }
  .btn.ghost { background: transparent; border: 2px solid rgba(255,255,255,.6); color: #fff; margin-left: .5rem; }
  .btn.ghost:hover { border-color: var(--yellow); color: var(--yellow); background: transparent; }
  .btn.outline { background: #fff; border: 2px solid var(--blue); color: var(--blue); padding: .5rem 1.1rem; font-size: .9rem; }
  .btn.outline:hover { background: var(--blue); color: #fff; }

  section { padding: 3rem 0; }
  h2 { margin: 0 0 .4rem; font-size: 1.8rem; color: var(--blue-dark); }
  .lead { color: var(--muted); margin: 0 0 1.6rem; }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 1.6rem; box-shadow: 0 6px 24px rgba(31,78,121,.08); }
  .translator { margin-top: -3.5rem; position: relative; }

  textarea { width: 100%; min-height: 150px; resize: vertical; background: #fff; color: var(--text); border: 1px solid var(--border); border-radius: 10px; padding: .9rem 1rem; font: inherit; font-size: 1.05rem; }
  textarea:focus { outline: 3px solid var(--yellow); border-color: var(--blue); }
  .row { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-top: .9rem; flex-wrap: wrap; }
  .count { color: var(--muted); font-size: .85rem; }
  .chips { display: flex; gap: .5rem; flex-wrap: wrap; margin-top: .9rem; }
  .chip { background: #eef3f9; border: 1px solid var(--border); color: var(--blue-dark); border-radius: 999px; padding: .3rem .9rem; font: inherit; font-size: .85rem; cursor: pointer; }
  .chip:hover { background: var(--yellow); border-color: var(--yellow); }

  #result { display: none; margin-top: 1.4rem; padding: 1.2rem 1.4rem; background: #fff9db; border: 2px solid var(--yellow); border-radius: 12px; }
  #result .label { color: var(--blue-dark); font-size: .8rem; text-transform: uppercase; letter-spacing: .08em; font-weight: 700; }
  #result .text { font-size: 1.9rem; line-height: 1.8; margin: .3rem 0 .8rem; font-family: "Segoe UI", Tahoma, "Noto Naskh Arabic", sans-serif; }
  #error { display: none; margin-top: 1.4rem; padding: 1rem 1.2rem; background: #fef2f2; border: 1px solid #fecaca; color: #b91c1c; border-radius: 12px; }

  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1.2rem; }
  .step { background: var(--card); border: 1px solid var(--border); border-top: 4px solid var(--yellow); border-radius: 14px; padding: 1.4rem; }
  .step .num { display: inline-flex; width: 34px; height: 34px; align-items: center; justify-content: center; background: var(--blue); color: #fff; border-radius: 50%; font-weight: 700; margin-bottom: .7rem; }
  .step h3 { margin: 0 0 .3rem; font-size: 1.1rem; color: var(--blue-dark); }
  .step p { margin: 0; color: var(--muted); font-size: .95rem; }
  .tags { display: flex; gap: .6rem; flex-wrap: wrap; margin-top: 1.2rem; }
  .tags span { background: #fff; border: 1px solid var(--blue); border-radius: 8px; padding: .3rem .8rem; font-size: .85rem; color: var(--blue); }

  footer { background: var(--blue-deep); color: #cbd9e8; padding: 2rem 0; font-size: .9rem; text-align: center; }
  footer b { color: var(--yellow); }
  @media (max-width: 640px) { .nav ul { display: none; } .btn.ghost { margin: .6rem 0 0; } }
</style>
</head>
<body>
<header class="nav">
  <div class="container">
    <a class="logo" href="#accueil">Darija<span>Translator</span></a>
    <ul>
      <li><a href="#traducteur">Traducteur</a></li>
      <li><a href="#fonctionnement">Fonctionnement</a></li>
      <li><a href="#apropos">À propos</a></li>
    </ul>
    <span class="badge">Client Python</span>
  </div>
</header>

<main>
  <div class="hero" id="accueil">
    <h1>Traduisez vers la <em>Darija marocaine</em></h1>
    <p>Un service REST Java propulsé par un LLM, consommé ici par un client Python avec authentification Basic.</p>
    <a class="btn" href="#traducteur">Essayer le traducteur</a>
    <a class="btn ghost" href="#fonctionnement">Comment ça marche</a>
  </div>

  <section id="traducteur" class="translator">
    <div class="container">
      <div class="card">
        <h2>Traducteur</h2>
        <p class="lead">Saisissez un texte (jusqu'à 5 000 caractères) et obtenez sa traduction.</p>
        <textarea id="input" maxlength="5000" placeholder="Texte à traduire..."></textarea>
        <div class="chips">
          <button type="button" class="chip" data-example="Hello, how are you? I would like to buy some bread.">Exemple : boulangerie</button>
          <button type="button" class="chip" data-example="Where is the nearest pharmacy?">Exemple : pharmacie</button>
          <button type="button" class="chip" data-example="Thank you very much for your help.">Exemple : remerciement</button>
        </div>
        <div class="row">
          <span class="count"><span id="count">0</span> / 5000</span>
          <button class="btn" id="translateBtn">Traduire</button>
        </div>
        <div id="result">
          <div class="label">Traduction en Darija</div>
          <div class="text" id="resultText" dir="rtl"></div>
          <button class="btn outline" id="copyBtn">Copier</button>
        </div>
        <div id="error"></div>
      </div>
    </div>
  </section>

  <section id="fonctionnement">
    <div class="container">
      <h2>Comment ça marche</h2>
      <p class="lead">Le parcours d'une demande, de la page jusqu'au modèle.</p>
      <div class="grid">
        <div class="step"><div class="num">1</div><h3>Page et client Python</h3><p>Le texte est transmis à <code>translate_client.py</code>, qui appelle l'API avec la bibliothèque <code>requests</code>.</p></div>
        <div class="step"><div class="num">2</div><h3>Backend WildFly</h3><p>Authentification Basic, validation du texte, puis appel de <code>TranslatorResource</code>.</p></div>
        <div class="step"><div class="num">3</div><h3>Gemini</h3><p>Le LLM traduit en Darija. La clé API reste côté serveur.</p></div>
      </div>
    </div>
  </section>

  <section id="apropos">
    <div class="container">
      <h2>À propos</h2>
      <p class="lead">Mini Project 2 : LLM-powered RESTful Web Service. Master WISD, encadré par Pr. El Habib Nfaoui.</p>
      <div class="tags">
        <span>Jakarta REST</span><span>WildFly 42</span><span>Google Gemini</span>
        <span>Python + requests</span><span>Basic Auth</span>
      </div>
    </div>
  </section>
</main>

<footer>Darija Translator · <b>Client Python</b> · Projet universitaire</footer>

<script>
  const $ = (id) => document.getElementById(id);

  function updateCount() { $("count").textContent = $("input").value.length; }
  $("input").addEventListener("input", updateCount);
  updateCount();

  document.querySelectorAll("[data-example]").forEach((b) => {
    b.addEventListener("click", () => {
      $("input").value = b.dataset.example;
      updateCount();
      $("input").focus();
    });
  });

  async function onTranslate() {
    $("result").style.display = "none";
    $("error").style.display = "none";
    $("translateBtn").disabled = true;
    $("translateBtn").textContent = "Traduction en cours...";
    try {
      const resp = await fetch("/api/translate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: $("input").value })
      });
      const data = await resp.json();
      if (resp.ok) {
        $("resultText").textContent = data.translation;
        $("result").style.display = "block";
      } else {
        $("error").textContent = data.error || "Erreur inconnue";
        $("error").style.display = "block";
      }
    } catch (e) {
      $("error").textContent = "Le serveur de démonstration ne répond pas.";
      $("error").style.display = "block";
    } finally {
      $("translateBtn").disabled = false;
      $("translateBtn").textContent = "Traduire";
    }
  }
  $("translateBtn").addEventListener("click", onTranslate);

  $("copyBtn").addEventListener("click", () => {
    navigator.clipboard.writeText($("resultText").textContent);
    $("copyBtn").textContent = "Copié ✓";
    setTimeout(() => { $("copyBtn").textContent = "Copier"; }, 1500);
  });
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status, payload):
        self._send(status, json.dumps(payload, ensure_ascii=False), "application/json; charset=utf-8")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, PAGE, "text/html; charset=utf-8")
        else:
            self._json(404, {"error": "Page introuvable"})

    def do_POST(self):
        if self.path != "/api/translate":
            self._json(404, {"error": "Route introuvable"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            text = str(payload.get("text", "")).strip()
        except (ValueError, UnicodeDecodeError):
            self._json(400, {"error": "Requête invalide"})
            return

        if not text:
            self._json(400, {"error": "Veuillez saisir un texte à traduire."})
            return
        if len(text) > MAX_LENGTH:
            self._json(400, {"error": f"Texte trop long (maximum {MAX_LENGTH} caractères)."})
            return

        try:
            self._json(200, {"translation": translate(text)})
        except RuntimeError as e:
            self._json(502, {"error": str(e)})

    def log_message(self, fmt, *args):
        pass  # journal HTTP silencieux dans le terminal


if __name__ == "__main__":
    print(f"Page de test : http://{HOST}:{PORT}  (Ctrl+C pour arrêter)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()