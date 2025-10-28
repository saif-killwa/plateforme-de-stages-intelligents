from flask import Blueprint, request, jsonify
from services.sentiment_service import SentimentAnalyzer
import logging

logger = logging.getLogger(__name__)

sentiment_bp = Blueprint('sentiment', __name__)
sentiment_analyzer = SentimentAnalyzer()

@sentiment_bp.route('/analyze', methods=['POST'])
def analyze_sentiment():
    """Analyser le sentiment d'un texte"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "Le champ 'text' est requis"}), 400
        
        result = sentiment_analyzer.analyze_text(data['text'])
        return jsonify({"success": True, "data": result})
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@sentiment_bp.route('/analyze/batch', methods=['POST'])
def analyze_batch():
    """Analyser plusieurs textes"""
    try:
        data = request.get_json()
        
        if not data or 'texts' not in data:
            return jsonify({"error": "Le champ 'texts' est requis"}), 400
        
        texts = data['texts']
        
        if not isinstance(texts, list):
            return jsonify({"error": "'texts' doit être une liste"}), 400
        
        results = sentiment_analyzer.analyze_batch(texts)
        
        return jsonify({
            "success": True,
            "data": results,
            "count": len(results)
        })
    
    except Exception as e:
        logger.error(f"Erreur: {e}")
        return jsonify({"success": False, "error": str(e)}), 500