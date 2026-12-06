<?php
declare(strict_types=1);
require __DIR__ . '/DarijaClient.php';

function h(string $s): string
{
    return htmlspecialchars($s, ENT_QUOTES, 'UTF-8');
}

$text = trim((string)($_POST['text'] ?? ''));
$translation = null;
$error = null;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    try {
        $translation = DarijaClient::fromEnv()->translate($text);
    } catch (RuntimeException $e) {
        $error = $e->getMessage();
    }
}
?>
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Darija Translator | Client PHP</title>
    <style>
        :root {
            --bg: #05070d;
            --surface: #0d1320;
            --surface2: #111a2c;
            --border: #1e293b;
            --text: #e5e7eb;
            --muted: #94a3b8;
            --blue: #2563eb;
            --blue-hover: #1d4ed8;
            --blue-light: #60a5fa;
            --err-bg: #2a0b0b;
            --err-border: #7f1d1d;
            --err-text: #fca5a5;
        }
        * { box-sizing: border-box; }
        html { scroll-behavior: smooth; }
        body {
            margin: 0;
            background: var(--bg);
            color: var(--text);
            font-family: "Segoe UI", system-ui, sans-serif;
            line-height: 1.6;
        }
        a { color: inherit; text-decoration: none; }
        .container { max-width: 1000px; margin: 0 auto; padding: 0 1.2rem; }

        /* Navigation */
        header.nav {
            position: sticky; top: 0; z-index: 10;
            background: rgba(5, 7, 13, .85);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid var(--border);
        }
        .nav .container { display: flex; align-items: center; justify-content: space-between; height: 64px; }
        .logo { font-weight: 700; font-size: 1.1rem; }
        .logo span { color: var(--blue-light); }
        .nav ul { display: flex; gap: 1.6rem; list-style: none; margin: 0; padding: 0; }
        .nav ul a { color: var(--muted); font-size: .95rem; }
        .nav ul a:hover { color: #fff; }
        .badge {
            border: 1px solid var(--blue); color: var(--blue-light);
            padding: .15rem .7rem; border-radius: 999px; font-size: .8rem;
        }

        /* Accueil */
        .hero { text-align: center; padding: 5rem 0 3rem; }
        .hero h1 {
            margin: 0 0 1rem; font-size: clamp(2rem, 6vw, 3.4rem); line-height: 1.15;
        }
        .hero h1 em {
            font-style: normal;
            background: linear-gradient(90deg, #60a5fa, #2563eb);
            -webkit-background-clip: text; background-clip: text; color: transparent;
        }
        .hero p { max-width: 620px; margin: 0 auto 2rem; color: var(--muted); font-size: 1.1rem; }
        .btn {
            display: inline-block; border: 0; cursor: pointer;
            background: var(--blue); color: #fff; font: inherit; font-weight: 600;
            padding: .8rem 1.6rem; border-radius: 10px;
        }
        .btn:hover { background: var(--blue-hover); }
        .btn.ghost { background: transparent; border: 1px solid var(--border); color: var(--text); }
        .btn.ghost:hover { border-color: var(--blue); }

        /* Traducteur */
        section { padding: 3rem 0; }
        h2 { margin: 0 0 .4rem; font-size: 1.8rem; }
        .lead { color: var(--muted); margin: 0 0 1.6rem; }
        .card {
            background: var(--surface); border: 1px solid var(--border);
            border-radius: 16px; padding: 1.6rem;
            box-shadow: 0 0 40px rgba(37, 99, 235, .08);
        }
        textarea {
            width: 100%; min-height: 150px; resize: vertical;
            background: var(--bg); color: var(--text);
            border: 1px solid var(--border); border-radius: 10px;
            padding: .9rem 1rem; font: inherit; font-size: 1.05rem;
        }
        textarea:focus { outline: 2px solid var(--blue); border-color: transparent; }
        .row { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-top: .9rem; flex-wrap: wrap; }
        .count { color: var(--muted); font-size: .85rem; }
        .chips { display: flex; gap: .5rem; flex-wrap: wrap; margin-top: .9rem; }
        .chip {
            background: var(--surface2); border: 1px solid var(--border); color: var(--muted);
            border-radius: 999px; padding: .3rem .9rem; font: inherit; font-size: .85rem; cursor: pointer;
        }
        .chip:hover { color: #fff; border-color: var(--blue); }
        .result {
            margin-top: 1.4rem; padding: 1.2rem 1.4rem;
            background: var(--surface2); border: 1px solid var(--blue); border-radius: 12px;
        }
        .result .label { color: var(--blue-light); font-size: .8rem; text-transform: uppercase; letter-spacing: .08em; }
        .result .text {
            font-size: 1.9rem; line-height: 1.8; margin: .3rem 0 .8rem;
            font-family: "Segoe UI", Tahoma, "Noto Naskh Arabic", sans-serif;
        }
        .error {
            margin-top: 1.4rem; padding: 1rem 1.2rem;
            background: var(--err-bg); border: 1px solid var(--err-border);
            color: var(--err-text); border-radius: 12px;
        }

        /* Fonctionnement */
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1.2rem; }
        .step { background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 1.4rem; }
        .step .num {
            display: inline-flex; width: 34px; height: 34px; align-items: center; justify-content: center;
            background: var(--blue); border-radius: 50%; font-weight: 700; margin-bottom: .7rem;
        }
        .step h3 { margin: 0 0 .3rem; font-size: 1.1rem; }
        .step p { margin: 0; color: var(--muted); font-size: .95rem; }
        .tags { display: flex; gap: .6rem; flex-wrap: wrap; margin-top: 1.2rem; }
        .tags span { background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: .3rem .8rem; font-size: .85rem; color: var(--blue-light); }

        footer { border-top: 1px solid var(--border); padding: 2rem 0; color: var(--muted); font-size: .9rem; text-align: center; }
        @media (max-width: 640px) { .nav ul { display: none; } .hero { padding-top: 3rem; } }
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
            <span class="badge">Client PHP</span>
        </div>
    </header>

    <main>
        <div class="container hero" id="accueil">
            <h1>Traduisez vers la <em>Darija marocaine</em></h1>
            <p>Un service REST Java propulsé par un LLM, consommé ici par un client PHP sécurisé avec une authentification Basic.</p>
            <a class="btn" href="#traducteur">Essayer le traducteur</a>
            <a class="btn ghost" href="#fonctionnement">Comment ça marche</a>
        </div>

        <section id="traducteur">
            <div class="container">
                <h2>Traducteur</h2>
                <p class="lead">Saisissez un texte (jusqu'à 5 000 caractères) et obtenez sa traduction.</p>
                <div class="card">
                    <form method="post" action="#traducteur">
                        <textarea id="input" name="text" maxlength="5000" placeholder="Texte à traduire..."><?= h($text) ?></textarea>
                        <div class="chips">
                            <button type="button" class="chip" data-example="Hello, how are you? I would like to buy some bread.">Exemple : boulangerie</button>
                            <button type="button" class="chip" data-example="Where is the nearest pharmacy?">Exemple : pharmacie</button>
                            <button type="button" class="chip" data-example="Thank you very much for your help.">Exemple : remerciement</button>
                        </div>
                        <div class="row">
                            <span class="count"><span id="count">0</span> / 5000</span>
                            <button class="btn" type="submit">Traduire</button>
                        </div>
                    </form>

                    <?php if ($error !== null): ?>
                        <div class="error"><?= h($error) ?></div>
                    <?php endif; ?>

                    <?php if ($translation !== null): ?>
                        <div class="result">
                            <div class="label">Traduction en Darija</div>
                            <div class="text" id="resultText" dir="rtl"><?= h($translation) ?></div>
                            <button class="btn ghost" type="button" id="copyBtn">Copier</button>
                        </div>
                    <?php endif; ?>
                </div>
            </div>
        </section>

        <section id="fonctionnement">
            <div class="container">
                <h2>Comment ça marche</h2>
                <p class="lead">Le parcours d'une demande, du formulaire jusqu'au modèle.</p>
                <div class="grid">
                    <div class="step"><div class="num">1</div><h3>Formulaire PHP</h3><p>Le texte est envoyé à la classe <code>DarijaClient</code>, qui appelle l'API avec cURL.</p></div>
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
                    <span>PHP + cURL</span><span>Basic Auth</span>
                </div>
            </div>
        </section>
    </main>

    <footer>Darija Translator · Client PHP · Projet universitaire</footer>

    <script>
        const input = document.getElementById('input');
        const count = document.getElementById('count');
        function updateCount() { count.textContent = input.value.length; }
        input.addEventListener('input', updateCount);
        updateCount();

        document.querySelectorAll('[data-example]').forEach(function (b) {
            b.addEventListener('click', function () {
                input.value = b.dataset.example;
                updateCount();
                input.focus();
            });
        });

        const copyBtn = document.getElementById('copyBtn');
        if (copyBtn) {
            copyBtn.addEventListener('click', function () {
                navigator.clipboard.writeText(document.getElementById('resultText').textContent);
                copyBtn.textContent = 'Copié ✓';
                setTimeout(function () { copyBtn.textContent = 'Copier'; }, 1500);
            });
        }
    </script>
</body>
</html>