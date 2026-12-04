# Darija Translator

Service REST Java permettant de traduire du texte vers la **Darija marocaine** à l'aide de **Google Gemini**. Le projet comprend un backend développé avec Jakarta REST et quatre clients : une extension Chrome, un client PHP, un client Python et une application mobile React Native.

**Projet :** Mini Project 2 – LLM-powered RESTful Web Service  
**Formation :** Master Informatique

## Architecture

| Diagramme de classes | Diagramme de déploiement |
|---|---|
| ![Diagramme de classes](docs/uml/class-diagram.png) | ![Diagramme de déploiement](docs/uml/deployment-diagram.png) |

Les applications clientes communiquent avec le backend en HTTP/JSON avec une authentification Basic. Le backend, déployé sur WildFly, envoie les demandes de traduction à l'API Google Gemini en HTTPS. La clé API est conservée côté serveur.

## Conformité au cahier des charges

| Exigence | Réalisation |
|---|---|
| Ressource REST `TranslatorResource` et méthode `translate()` | `backend/.../TranslatorResource.java` |
| Jakarta RESTful Web Services | Jakarta REST avec RESTEasy sur WildFly 42 |
| Intégration d'un LLM | Google Gemini (`gemini-3.5-flash-lite` par défaut) |
| Tests HTTP | Collection Postman de 9 requêtes avec assertions |
| Authentification Basic | Sécurité gérée par WildFly |
| Extension Chrome | Manifest V3, Side Panel et menu contextuel |
| Client PHP | `clients/php/` |
| Client Python | `clients/python/` |
| Application mobile | React Native avec Expo |
| Diagrammes UML | Diagrammes de classes et de déploiement |
| Fonctionnalités facultatives | Voix et LLM local non réalisés |

## Structure du projet

```text
backend/                 Backend Java (Maven, WAR)
clients/
  chrome-extension/      Extension Chrome (Manifest V3)
  php/                   Client PHP
  python/                Client Python
  darija-mobile/         Application mobile (Expo)
docs/
  postman/               Collection de tests Postman
  uml/                   Sources PlantUML et diagrammes PNG
README.md                Documentation du projet
```

## Prérequis

Les outils utilisés pour développer et tester le projet sont :

- JDK 21 ou supérieur (JDK 25.0.1 utilisé).
- Apache Maven (version 3.10.0 utilisée).
- WildFly 42.0.0.Final.
- Une clé API Google Gemini : https://aistudio.google.com/apikey
- Python 3 (version 3.14 utilisée).
- PHP 8.0 ou supérieur avec l'extension cURL.
- Node.js (version 26.13.0 utilisée) et npm (version 11.20.0 utilisée).
- Google Chrome pour l'extension.
- Expo Go pour tester l'application mobile sur Android.

## Installation et configuration du backend

### 1. Configurer la clé API Gemini

La clé API doit être définie dans une variable d'environnement Windows. Elle ne doit pas être ajoutée au code source.

Dans PowerShell :

```powershell
setx GEMINI_API_KEY "VOTRE_CLE_API_GEMINI"
```

Le modèle utilisé par défaut est `gemini-3.5-flash-lite`. Il est possible de choisir un autre modèle en définissant :

```powershell
setx GEMINI_MODEL "NOM_DU_MODELE"
```

Après avoir exécuté ces commandes, ouvrir un nouveau terminal PowerShell pour prendre en compte les variables.

Pour afficher les modèles accessibles avec la clé configurée :

```powershell
(Invoke-RestMethod "https://generativelanguage.googleapis.com/v1beta/models" -Headers @{"x-goog-api-key"=$env:GEMINI_API_KEY}).models.name
```

### 2. Créer l'utilisateur de l'API

Depuis le dossier `bin` de WildFly :

```powershell
cd C:\wildfly-42.0.0.Final\bin
```

Créer un utilisateur applicatif avec le rôle `api-users` :

```powershell
.\add-user.bat -a -u darija -p "VOTRE_MOT_DE_PASSE" -g api-users
```

Choisir un mot de passe personnel et le conserver en dehors du dépôt Git.

### 3. Construire et déployer le backend

Depuis le dossier du projet :

```powershell
cd C:\Users\YEP\dev\LLM-powered-RESTful-Web-Service-for-Moroccan-Darija-Translation\backend
```

Construire le fichier WAR :

```powershell
mvn clean package
```

Copier le fichier généré dans le dossier de déploiement de WildFly :

```powershell
Copy-Item .\target\darija-translator.war "C:\wildfly-42.0.0.Final\standalone\deployments\"
```

Démarrer WildFly :

```powershell
cd C:\wildfly-42.0.0.Final\bin
.\standalone.bat -b 0.0.0.0
```

Le terminal doit rester ouvert pendant l'utilisation du service.

L'option `-b 0.0.0.0` permet également d'accéder au backend depuis un téléphone connecté au même réseau. Si nécessaire, autoriser le port 8080 dans le pare-feu Windows pour le réseau privé.

**URL de base :**

```text
http://localhost:8080/darija-translator/api
```

## API REST

| Méthode | Endpoint | Authentification | Description |
|---|---|---|---|
| GET | `/health` | Aucune | Vérification de l'état du service |
| POST | `/translate` | Basic Auth (`api-users`) | Traduction d'un texte en Darija |

### Exemple de requête

```http
POST /darija-translator/api/translate
Content-Type: application/json
```

```json
{
  "text": "Hello, how are you?"
}
```

### Exemple de réponse

```json
{
  "original": "Hello, how are you?",
  "translation": "..."
}
```

### Gestion des erreurs

Les erreurs applicatives sont retournées sous forme de JSON avec un code HTTP et un message explicatif.

| Code HTTP | Description |
|---|---|
| 400 | Texte absent ou vide, JSON invalide ou texte dépassant 5 000 caractères |
| 401 | Identifiants Basic absents ou incorrects |
| 422 | Texte bloqué par les filtres de sécurité du modèle |
| 429 | Quota ou limite de requêtes Gemini dépassé |
| 500 | Erreur interne du serveur, par exemple clé API Gemini absente |
| 502 | Erreur de communication avec le service LLM |
| 504 | Délai d'attente dépassé |

La réponse 401 est générée par la sécurité de WildFly ; son corps n'est pas nécessairement au format JSON.

### Tester une traduction avec cURL

Depuis PowerShell :

```powershell
curl.exe -u darija -X POST `
  -H "Content-Type: application/json" `
  --data-binary '{"text":"Hello, how are you?"}' `
  http://localhost:8080/darija-translator/api/translate
```

cURL demande le mot de passe dans le terminal. Il n'est donc pas nécessaire de l'écrire directement dans la commande.

## Tests avec Postman

La collection de tests se trouve dans :

```text
docs/postman/darija-translator.postman_collection.json
```

Pour lancer les tests :

1. Ouvrir Postman.
2. Importer le fichier de la collection.
3. Vérifier les variables `baseUrl`, `username` et `password`.
4. Renseigner les identifiants de l'utilisateur créé dans WildFly.
5. Lancer le Collection Runner.

La collection contient 9 requêtes avec des assertions couvrant les cas de succès, les erreurs HTTP, l'authentification et le préflight CORS.

Les tests qui sollicitent Gemini nécessitent une clé API valide et un quota disponible.

## Applications clientes

### Client Python

Le client Python utilise la bibliothèque `requests`.

Installation :

```powershell
cd clients\python

python -m venv .venv

.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Définir le mot de passe dans la session PowerShell :

```powershell
$env:DARIJA_PASSWORD = "VOTRE_MOT_DE_PASSE"
```

Exécuter une traduction :

```powershell
.\.venv\Scripts\python.exe translate_client.py "Hello, I would like to buy some bread."
```

Les variables de configuration disponibles sont :

- `DARIJA_API_URL` : URL de l'API.
- `DARIJA_USER` : nom d'utilisateur.
- `DARIJA_PASSWORD` : mot de passe.

### Client PHP

Le client PHP utilise cURL pour communiquer avec le backend.

Depuis PowerShell :

```powershell
cd clients\php
```

Définir le mot de passe :

```powershell
$env:DARIJA_PASSWORD = "VOTRE_MOT_DE_PASSE"
```

Démarrer le serveur PHP :

```powershell
php -S localhost:8000
```

Ouvrir ensuite :

```text
http://localhost:8000
```

Le client utilise les variables `DARIJA_API_URL`, `DARIJA_USER` et `DARIJA_PASSWORD`.

### Extension Chrome (Manifest V3)

Pour installer l'extension :

1. Ouvrir `chrome://extensions`.
2. Activer le mode développeur.
3. Cliquer sur **Charger l'extension non empaquetée**.
4. Sélectionner le dossier `clients/chrome-extension`.
5. Cliquer sur l'icône de l'extension pour ouvrir le panneau latéral.
6. Dans les paramètres, renseigner l'URL de l'API et les identifiants.
7. Sur une page web, sélectionner un texte, faire un clic droit et choisir **Traduire en Darija**.

Le texte sélectionné est automatiquement repris dans le panneau latéral pour être traduit.

### Application mobile (React Native et Expo)

Depuis PowerShell :

```powershell
cd clients\darija-mobile
```

Installer les dépendances :

```powershell
npm.cmd install
```

Démarrer l'application :

```powershell
npx.cmd expo start
```

Scanner le QR code avec Expo Go sur un téléphone Android connecté au même réseau Wi-Fi que l'ordinateur.

Pour permettre la communication avec le backend, modifier l'adresse IP dans :

```text
src/config/api.ts
```

Utiliser l'adresse IPv4 actuelle de l'ordinateur avec le port 8080 et le chemin de l'API :

```text
http://ADRESSE_IP_DU_PC:8080/darija-translator/api
```

`localhost` ne doit pas être utilisé dans la configuration mobile, car il désigne le téléphone et non l'ordinateur qui exécute WildFly.

Les identifiants sont renseignés directement dans l'application.

## Sécurité

- L'authentification Basic est gérée par le conteneur WildFly.
- La protection de l'API est définie dans `web.xml`.
- Le déploiement utilise le domaine de sécurité `other` et le royaume `ApplicationRealm` de WildFly.
- Le rôle `api-users` est requis pour accéder à l'endpoint de traduction.
- L'endpoint `/health` reste accessible sans authentification.
- Les requêtes de préflight CORS (`OPTIONS`) sont autorisées sans identifiants.
- La clé API Gemini et les mots de passe ne doivent pas être enregistrés dans le dépôt.
- Le protocole HTTP est utilisé pour le développement local. Un déploiement en production doit être configuré en HTTPS.

## Limites et améliorations possibles

Certaines fonctionnalités facultatives ne sont pas incluses dans cette version :

- Traduction vocale (voice-to-voice).
- Lecture audio du texte traduit (text-to-speech).
- Utilisation d'un LLM local.

D'autres améliorations possibles concernent le déploiement mobile autonome (APK), la configuration HTTPS et la gestion des changements d'adresse IP sur le réseau local.

## Auteur

**AAMRANI AMINA**  
Master Informatique

**Encadrant :** Pr. El Habib Nfaoui