# Darija Translator

Service REST Java permettant de traduire du texte vers la **Darija marocaine** à l'aide de **Google Gemini**. Le projet comprend un backend développé avec Jakarta REST et quatre clients : une extension Chrome, un client PHP, un client Python et une application mobile React Native.

**Projet :** Mini Project 2 – LLM-powered RESTful Web Service  
**Formation :** Master Informatique

## Démonstration vidéo

[Voir la démonstration (5 min)](https://drive.google.com/file/d/1KmyyBRIHdxgdtZqnmzf6pOPEPc7TKwzU/view?usp=sharing)

## Architecture

| Diagramme de classes | Diagramme de déploiement |
|---|---|
| ![Diagramme de classes](docs/uml/class-diagram.png) | ![Diagramme de déploiement](docs/uml/deployment-diagram.png) |

Les applications clientes communiquent avec le backend en HTTP/JSON avec une authentification Basic. Le backend, déployé sur WildFly, envoie les demandes de traduction à l'API Google Gemini en HTTPS. La clé API est conservée côté serveur.

### Diagramme de séquence

Parcours d'une requête `POST /translate` : authentification Basic par WildFly, validation, appel à Gemini et cas d'erreur.

![Diagramme de séquence](docs/uml/sequence-diagram.png)

## Conformité au cahier des charges

| Exigence | Réalisation |
|---|---|
| Ressource REST `TranslatorResource` et méthode `translate()` | `backend/src/main/java/ma/darija/translator/TranslatorResource.java` |
| Jakarta RESTful Web Services | Jakarta REST avec RESTEasy sur WildFly 42 |
| Intégration d'un LLM | Google Gemini (`gemini-3.5-flash-lite` par défaut) |
| Tests HTTP | Collection Postman de 9 requêtes (18 assertions) |
| Authentification Basic | Sécurité déclarative gérée par WildFly (`web.xml`, Elytron) |
| Extension Chrome | Manifest V3, Side Panel et menu contextuel |
| Extension : lecture à voix haute (text-to-speech) | Bouton « Écouter » dans le panneau latéral (API `speechSynthesis`) |
| Client PHP | `clients/php/` |
| Client Python | `clients/python/` (ligne de commande et page web de démonstration) |
| Application mobile | React Native avec Expo |
| UML : diagrammes de classes et de déploiement | `docs/uml/` (sources PlantUML et images PNG) |
| UML : diagramme de séquence (facultatif) | `docs/uml/sequence-diagram.puml` et `.png` |
| Fonctionnalités facultatives | Traduction vocale, LLM local et conteneur embarqué non réalisés |
| Vidéo de démonstration (5 minutes) | Lien en haut de ce document |

## Structure du projet

```text
backend/                 Backend Java (Maven, WAR)
clients/
  chrome-extension/      Extension Chrome (Manifest V3)
  php/                   Client PHP
  python/                Client Python (CLI et page web de démonstration)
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

Depuis le dossier `bin` de WildFly (`<WILDFLY_HOME>` désigne le dossier d'installation, par exemple `C:\wildfly-42.0.0.Final`) :

```powershell
cd <WILDFLY_HOME>\bin
```

Créer un utilisateur applicatif avec le rôle `api-users` :

```powershell
.\add-user.bat -a -u darija -p "VOTRE_MOT_DE_PASSE" -g api-users
```

Choisir un mot de passe personnel et le conserver en dehors du dépôt Git.

### 3. Construire et déployer le backend

Depuis la racine du dépôt :

```powershell
cd backend
mvn clean package
```

Copier le fichier généré dans le dossier de déploiement de WildFly :

```powershell
Copy-Item .\target\darija-translator.war "<WILDFLY_HOME>\standalone\deployments\"
```

Démarrer WildFly :

```powershell
cd <WILDFLY_HOME>\bin
.\standalone.bat -b 0.0.0.0
```

Le terminal doit rester ouvert pendant l'utilisation du service.

L'option `-b 0.0.0.0` permet d'accéder au backend depuis un téléphone connecté au même réseau. Si nécessaire, autoriser le port 8080 dans le pare-feu Windows pour le réseau privé uniquement. Pour un usage local seul, `.\standalone.bat` suffit.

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
Authorization: Basic ...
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

Les erreurs applicatives sont retournées sous forme de JSON `{"status": ..., "message": ...}`.

| Code HTTP | Description |
|---|---|
| 400 | Texte absent ou vide, JSON invalide ou texte dépassant 5 000 caractères |
| 401 | Identifiants Basic absents ou incorrects |
| 422 | Texte bloqué par les filtres de sécurité du modèle |
| 429 | Quota ou limite de requêtes Gemini dépassé |
| 500 | Erreur interne du serveur, par exemple clé API Gemini absente |
| 502 | Erreur de communication ou de configuration avec le service LLM |
| 504 | Délai d'attente dépassé |

La réponse 401 est générée par la sécurité de WildFly ; son corps n'est pas au format JSON.

### Tester une traduction avec cURL

Sous PowerShell, les guillemets doubles envoyés à `curl.exe` sont altérés : le corps JSON est donc passé par un fichier.

```powershell
'{"text":"Hello, how are you?"}' | Set-Content -Encoding ascii requete.json

curl.exe -u darija -X POST `
  -H "Content-Type: application/json" `
  --data-binary "@requete.json" `
  http://localhost:8080/darija-translator/api/translate
```

cURL demande le mot de passe dans le terminal : il n'est pas écrit dans la commande. Supprimer ensuite `requete.json`.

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

La collection contient 9 requêtes et 18 assertions couvrant les cas de succès, les erreurs HTTP, l'authentification (401) et le préflight CORS.

Les tests qui sollicitent Gemini nécessitent une clé API valide et un quota disponible.

## Applications clientes

### Client Python

Le client Python utilise la bibliothèque `requests`.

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

Variables de configuration :

- `DARIJA_API_URL` : URL de l'API (facultative).
- `DARIJA_USER` : nom d'utilisateur (facultatif, `darija` par défaut).
- `DARIJA_PASSWORD` : mot de passe (obligatoire).

#### Page web de démonstration

Le fichier `web_demo.py` lance un petit serveur local (bibliothèque standard de Python, aucune dépendance supplémentaire) qui affiche un formulaire et appelle le backend avec `translate_client.py`. Il utilise les mêmes variables d'environnement que le client en ligne de commande.

```powershell
cd clients\python
$env:DARIJA_PASSWORD = "VOTRE_MOT_DE_PASSE"
.\.venv\Scripts\python.exe web_demo.py
```

Ouvrir ensuite http://127.0.0.1:5000 et arrêter le serveur avec `Ctrl+C`. Cette page est accessible uniquement depuis l'ordinateur local.

### Client PHP

Le client PHP utilise cURL pour communiquer avec le backend.

```powershell
cd clients\php
$env:DARIJA_PASSWORD = "VOTRE_MOT_DE_PASSE"
php -S localhost:8000
```

Ouvrir ensuite http://localhost:8000. Le client utilise les mêmes variables que le client Python.

### Extension Chrome (Manifest V3)

Pour installer l'extension :

1. Ouvrir `chrome://extensions`.
2. Activer le mode développeur.
3. Cliquer sur **Charger l'extension non empaquetée**.
4. Sélectionner le dossier `clients/chrome-extension`.
5. Cliquer sur l'icône de l'extension pour ouvrir le panneau latéral.
6. Dans les paramètres, renseigner l'URL de l'API, l'utilisateur et le mot de passe.
7. Sur une page web, sélectionner un texte, faire un clic droit et choisir **Traduire en Darija** : le texte est repris automatiquement dans le panneau latéral et traduit.
8. Cliquer sur **🔊 Écouter** sous la traduction pour la lire à voix haute. La lecture utilise l'API `speechSynthesis` du navigateur (aucune permission supplémentaire, aucune modification du backend). Une voix `ar-MA` est utilisée si elle est installée, sinon une autre voix arabe.

### Application mobile (React Native et Expo)

```powershell
cd clients\darija-mobile
npm.cmd install
npx.cmd expo start
```

Scanner le QR code avec Expo Go sur un téléphone Android connecté au même réseau Wi-Fi que l'ordinateur.

Pour permettre la communication avec le backend, modifier l'adresse dans :

```text
src/config/api.ts
```

Utiliser l'adresse IPv4 actuelle de l'ordinateur, avec le port 8080 et le chemin de l'API :

```text
http://ADRESSE_IP_DU_PC:8080/darija-translator/api
```

`localhost` ne doit pas être utilisé dans la configuration mobile, car il désigne le téléphone et non l'ordinateur qui exécute WildFly.

Les identifiants sont renseignés directement dans l'application.

## Sécurité

- L'authentification Basic est gérée par le conteneur WildFly.
- La protection de l'API est définie dans `web.xml` ; `jboss-web.xml` associe l'application au domaine de sécurité `other`, relié à l'`ApplicationDomain` d'Elytron (royaume `ApplicationRealm`).
- Le rôle `api-users` est requis pour `POST /translate`.
- L'endpoint `/health` reste accessible sans authentification.
- Les requêtes de préflight CORS (`OPTIONS`) sont autorisées sans identifiants.
- La clé API Gemini et les mots de passe ne sont pas enregistrés dans le dépôt.
- Le protocole HTTP est utilisé pour le développement local. Un déploiement en production doit être configuré en HTTPS.

## Limites et améliorations possibles

- Fonctionnalités facultatives non réalisées : traduction vocale (voice-to-voice), LLM local et conteneur embarqué.
- La lecture à voix haute utilise les voix arabes installées sur le système, généralement de l'arabe standard et non de la Darija : la prononciation est donc approximative.
- Le déploiement mobile autonome (APK) demanderait d'autoriser le trafic HTTP en clair ou de passer en HTTPS.
- L'adresse IP de l'ordinateur peut changer selon le réseau : elle doit alors être mise à jour dans la configuration mobile.
- Les identifiants de l'extension Chrome sont stockés en clair dans le profil du navigateur.

## Auteur

**AAMRANI AMINA**  
Master WISD

**Encadrant :** Pr. El Habib Nfaoui