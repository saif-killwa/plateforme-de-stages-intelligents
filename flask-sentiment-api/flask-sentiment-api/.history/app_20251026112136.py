from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database.database import init_db
from routes.posts import posts_bp
from routes.sentiment import sentiment_bp
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Créer l'application Flask
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialiser la base de données
with app.app_context():
    init_db()

# Enregistrer les blueprints
app.register_blueprint(sentiment_bp, url_prefix='/api/sentiment')
app.register_blueprint(posts_bp, url_prefix='/api/posts')


@app.route('/')
def home():
    return jsonify({
        "message": "🎉 API de Gestion de Communauté avec Analyse de Sentiment",
        "version": "2.0",
        "endpoints": {
            "sentiment": {
                "analyze": "POST /api/sentiment/analyze",
                "batch": "POST /api/sentiment/analyze/batch"
            },
            "posts": {
                "list": "GET /api/posts",
                "get": "GET /api/posts/<id>",
                "create": "POST /api/posts",
                "update": "PUT /api/posts/<id>",
                "delete": "DELETE /api/posts/<id>",
                "stats": "GET /api/posts/stats"
            },
            "users": {
                "create": "POST /api/posts/users",
                "list": "GET /api/posts/users"
            }
        }
    })


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy",
        "database": "connected",
        "model": Config.SENTIMENT_MODEL
    })


if __name__ == '__main__':
    print("🚀 Démarrage de l'API Flask avec Base de Données...")
    print(f"📍 URL: http://localhost:{Config.PORT}")
    print("📊 Base de données: SQLite (community.db)")
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)