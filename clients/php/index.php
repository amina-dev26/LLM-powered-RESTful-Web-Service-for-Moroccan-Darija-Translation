<?php
declare(strict_types=1);
require __DIR__ . '/DarijaClient.php';

function h(string $s): string
{
    return htmlspecialchars($s, ENT_QUOTES, 'UTF-8');
}

$text = trim($_POST['text'] ?? '');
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
    <title>Traducteur Darija</title>
    <style>
        :root {
            --black: #0a0a0a;
            --panel: #161616;
            --panel-2: #1f1f1f;
            --border: #2e2e2e;
            --text: #f5f5f5;
            --muted: #a3a3a3;
            --red: #dc2626;
            --red-dark: #b91c1c;
            --red-soft: #3b0d0d;
        }

        * { box-sizing: border-box; }

        body {
            margin: 0;
            min-height: 100vh;
            padding: 2.5rem 1rem;
            background: radial-gradient(circle at top, #1c0707 0%, var(--black) 55%);
            color: var(--text);
            font-family: "Segoe UI", system-ui, sans-serif;
        }

        .card {
            max-width: 680px;
            margin: 0 auto;
            background: var(--panel);
            border: 1px solid var(--border);
            border-top: 4px solid var(--red);
            border-radius: 14px;
            padding: 2rem;
            box-shadow: 0 10px 35px rgba(0, 0, 0, .6);
        }

        h1 {
            margin: 0 0 .3rem;
            font-size: 1.7rem;
            letter-spacing: .3px;
        }
        h1 span { color: var(--red); }

        .sub {
            margin: 0 0 1.5rem;
            color: var(--muted);
            font-size: .9rem;
        }

        textarea {
            width: 100%;
            padding: .9rem;
            font: inherit;
            font-size: 1rem;
            color: var(--text);
            background: var(--panel-2);
            border: 1px solid var(--border);
            border-radius: 10px;
            resize: vertical;
            min-height: 130px;
        }
        textarea::placeholder { color: #6b6b6b; }
        textarea:focus {
            outline: 2px solid var(--red);
            border-color: transparent;
        }

        button {
            width: 100%;
            margin-top: .9rem;
            padding: .8rem 1.4rem;
            font: inherit;
            font-size: 1rem;
            font-weight: 600;
            color: #fff;
            background: var(--red);
            border: 0;
            border-radius: 10px;
            cursor: pointer;
            transition: background .15s;
        }
        button:hover { background: var(--red-dark); }

        .result {
            margin-top: 1.4rem;
            padding: 1.1rem 1.3rem;
            background: var(--panel-2);
            border: 1px solid var(--border);
            border-right: 4px solid var(--red);
            border-radius: 10px;
            font-size: 1.7rem;
            line-height: 1.7;
            word-break: break-word;
        }

        .error {
            margin-top: 1.4rem;
            padding: 1rem 1.2rem;
            background: var(--red-soft);
            border: 1px solid var(--red-dark);
            color: #fecaca;
            border-radius: 10px;
            font-size: .95rem;
        }

        footer {
            max-width: 680px;
            margin: 1rem auto 0;
            text-align: center;
            color: #5a5a5a;
            font-size: .8rem;
        }
    </style>
</head>
<body>
    <div class="card">
        <h1>Traducteur vers la <span>Darija</span></h1>
        <p class="sub">Client PHP : traduction par LLM via le service REST</p>

        <form method="post">
            <textarea name="text" rows="5" placeholder="Texte à traduire..."><?= h($text) ?></textarea>
            <button type="submit">Traduire</button>
        </form>

        <?php if ($error !== null): ?>
            <div class="error"><?= h($error) ?></div>
        <?php endif; ?>

        <?php if ($translation !== null): ?>
            <div class="result" dir="rtl"><?= h($translation) ?></div>
        <?php endif; ?>
    </div>
    <footer>Darija Translator &middot; Client PHP</footer>
</body>
</html>