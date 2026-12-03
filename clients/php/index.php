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
    <title>Traducteur Darija</title>
    <style>
        body { font-family: sans-serif; max-width: 640px; margin: 2rem auto; padding: 0 1rem; }
        textarea { width: 100%; box-sizing: border-box; }
        .result { margin-top: 1rem; padding: 1rem; background: #eef7ee; font-size: 1.3rem; }
        .error { margin-top: 1rem; padding: 1rem; background: #fdeaea; color: #a00; }
    </style>
</head>
<body>
<h1>Traducteur vers la Darija</h1>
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
</body>
</html>
