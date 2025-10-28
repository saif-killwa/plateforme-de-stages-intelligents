Cette application est une API Flask intelligente qui combine la gestion de contenu (posts) avec une analyse automatique du sentiment à l’aide d’un modèle NLP (traitement du langage naturel).
Elle permet d’analyser le ton (positif, négatif ou neutre) de textes publiés par les utilisateurs, et de stocker ces informations dans une base de données pour des statistiques ou de la modération automatique.

L’application s’intègre parfaitement avec un frontend Angular, grâce à la configuration CORS activée pour http://localhost:4200.

⚙️ Fonctionnalités principales
🔹 1. Analyse de sentiment

Utilise le modèle nlptown/bert-base-multilingual-uncased-sentiment (Hugging Face).

Détecte le ton émotionnel d’un texte (positif / négatif / neutre).

Retourne également :

le label brut du modèle (ex : 5 stars, 2 stars)

le score de confiance du modèle

la liste complète des scores pour toutes les classes possibles

Gérée via une classe singleton SentimentAnalyzer pour éviter le rechargement multiple du modèle.

🔹 2. Gestion des posts

Permet de créer, lister, modifier et supprimer des publications.

Chaque post peut être analysé automatiquement pour connaître son sentiment.

Inclut des routes REST API claires :

GET /api/posts

GET /api/posts/<id>

POST /api/posts

PUT /api/posts/<id>

DELETE /api/posts/<id>

GET /api/posts/stats

🔹 3. Endpoints d’analyse

POST /api/sentiment/analyze → analyse un texte unique.

POST /api/sentiment/analyze/batch → analyse une liste de textes.

Retourne un JSON structuré avec le sentiment, le score et les détails de confiance.

🔹 4. Architecture propre et modulaire

Utilisation de Blueprints Flask (routes/sentiment.py, routes/posts.py).

Fichier de configuration centralisé (config.py).

Gestion du logging pour le suivi des erreurs et du chargement du modèle.

Base de données SQLite initialisée automatiquement (database/database.py).

Compatibilité avec Angular grâce à CORS configuré sur le port 4200.

🧩 Structure du projet
📂 project_root/
│
├── app.py                    # Point d’entrée de l’application Flask
├── config.py                 # Configuration (modèle, base, port, etc.)
│
├── database/
│   └── database.py           # Initialisation et connexion à la base SQLite
│
├── routes/
│   ├── posts.py              # Routes CRUD pour les posts
│   └── sentiment.py          # Routes d’analyse de sentiment
│
├── models/
│   └── sentiment_analyzer.py # Classe SentimentAnalyzer (singleton Hugging Face)
│
└── requirements.txt          # Dépendances Python

🚀 Technologies utilisées

Python 3.x

Flask – Framework web léger

Flask-CORS – Gestion des requêtes cross-origin (Angular)

SQLite – Base de données locale

Hugging Face Transformers – Modèle BERT multilingue

Logging Python – Suivi et journalisation des erreurs

🧪 Exemple d’utilisation API
🔸 Analyser un texte

Requête :

POST http://localhost:5000/api/sentiment/analyze
Content-Type: application/json

{
  "text": "J'adore cette application, elle est incroyable !"
}


Réponse :

{
  "original_label": "5 stars",
  "sentiment": "positive",
  "score": 0.98,
  "confidence": 0.98
}

🩺 Vérification de l’état du serveur

Route :

GET http://localhost:5000/api/health


Réponse :

{
  "status": "healthy",
  "database": "connected",
  "model": "nlptown/bert-base-multilingual-uncased-sentiment"
}

🔧 Lancer l’application
1️⃣ Créer un environnement virtuel :
python -m venv venv
source venv/bin/activate  # (ou venv\Scripts\activate sur Windows)

2️⃣ Installer les dépendances :
pip install -r requirements.txt

3️⃣ Lancer le serveur Flask :
python app.py

4️⃣ Accéder à l’API :

🌍 http://localhost:5000

📊 Exemple d’intégration Angular

Ton application Angular peut envoyer des requêtes à :

http://localhost:5000/api/sentiment/analyze

http://localhost:5000/api/posts

Les réponses JSON peuvent être utilisées pour :

afficher les résultats de sentiment

filtrer ou modérer les commentaires négatifs

générer des statistiques visuelles
