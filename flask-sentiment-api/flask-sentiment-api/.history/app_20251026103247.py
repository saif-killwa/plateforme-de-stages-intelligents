from flask import Flask, request, jsonify
from flask_cors import CORS
from services.sentiment_service import SentimentAnalyzer
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Initialiser le service de sentiment
sentiment_analyzer = SentimentAnalyzer()

@app.route('/')
def home():
    return jsonify({
        "message": "API d'Analyse de Sentiment",
        "version": "1.0",
        "endpoints": {
            "analyze": "/api/analyze (POST)",
            "health": "/api/health (GET)"
        }
    })

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy",
        "model": Config.SENTIMENT_MODEL
    })

@app.route('/api/analyze', methods=['POST'])
def analyze_sentiment():
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "Le champ 'text' est requis"}), 400
        
        result = sentiment_analyzer.analyze_text(data['text'])
        return jsonify({"success": True, "data": result})
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    print("🚀 Démarrage de l'API Flask...")
    print(f"📍 URL: http://localhost:{Config.PORT}")
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)