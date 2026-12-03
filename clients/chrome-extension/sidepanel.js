
const DEFAULTS = {
    apiUrl: 'http://localhost:8080/darija-translator/api',
    username: 'darija',
    password: ''
};

const $ = (id) => document.getElementById(id);

async function translate(text) {
    const { apiUrl, username, password } = await chrome.storage.local.get(DEFAULTS);
    if (!password) throw new Error('Mot de passe manquant : renseignez les paramètres.');

    const bytes = new TextEncoder().encode(`${username}:${password}`);
    const token = btoa(String.fromCharCode(...bytes));

    let resp;
    try {
        resp = await fetch(`${apiUrl}/translate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Basic ${token}`
            },
            body: JSON.stringify({ text })
        });
    } catch (e) {
        throw new Error('Serveur injoignable');
    }

    if (resp.ok) {
        return (await resp.json()).translation;
    }

    let message = resp.statusText;
    try {
        message = (await resp.json()).message || message;
    } catch (e) {
        // Le corps de la réponse n'est pas du JSON.
    }

    throw new Error(`HTTP ${resp.status} : ${message}`);
}

async function onTranslate() {
    $('result').style.display = 'none';
    $('error').style.display = 'none';
    $('translateBtn').disabled = true;

    try {
        $('result').textContent = await translate($('input').value);
        $('result').style.display = 'block';
    } catch (e) {
        $('error').textContent = e.message;
        $('error').style.display = 'block';
    } finally {
        $('translateBtn').disabled = false;
    }
}

async function loadSettings() {
    const s = await chrome.storage.local.get(DEFAULTS);
    $('apiUrl').value = s.apiUrl;
    $('username').value = s.username;
    $('password').value = s.password;
}

async function saveSettings() {
    await chrome.storage.local.set({
        apiUrl: $('apiUrl').value.trim().replace(/\/$/, ''),
        username: $('username').value.trim(),
        password: $('password').value
    });

    $('saved').textContent = 'Enregistré';
    setTimeout(() => {
        $('saved').textContent = '';
    }, 1500);
}

$('translateBtn').addEventListener('click', onTranslate);
$('saveBtn').addEventListener('click', saveSettings);
loadSettings();

let handlingPending = false;

async function handlePending() {
    if (handlingPending) return;

    handlingPending = true;

    try {
        const { pendingText } =
            await chrome.storage.session.get('pendingText');

        if (!pendingText) return;

        await chrome.storage.session.remove('pendingText');

        $('input').value = pendingText;

        onTranslate();
    } finally {
        handlingPending = false;
    }
}

chrome.storage.onChanged.addListener((changes, area) => {
    if (
        area === 'session' &&
        changes.pendingText &&
        changes.pendingText.newValue
    ) {
        handlePending();
    }
});

handlePending();
