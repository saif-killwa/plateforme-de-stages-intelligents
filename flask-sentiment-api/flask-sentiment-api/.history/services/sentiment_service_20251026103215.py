from transformers import pipeline
from config import Config
import logging

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    _instance = None
    _pipeline = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SentimentAnalyzer, cls).__new__(cls)
            cls._instance._initialize_model()
        return cls._instance
    
    def _initialize_model(self):
        """Initialise le modèle une seule fois"""
        try:
            logger.info("Chargement du modèle de sentiment...")
            self._pipeline = pipeline(
                "sentiment-analysis",
                model=Config.SENTIMENT_MODEL,
                top_k=None
            )
            logger.info("Modèle chargé avec succès!")
        except Exception as e:
            logger.error(f"Erreur lors du chargement du modèle: {e}")
            raise
    
    def analyze_text(self, text):
        """Analyse le sentiment d'un texte"""
        if not text or len(text.strip()) == 0:
            return {
                "error": "Texte vide",
                "sentiment": "neutral",
                "score": 0.0,
                "confidence": 0.0
            }
        
        try:
            text = text[:500]
            results = self._pipeline(text)[0]
            best_result = max(results, key=lambda x: x['score'])
            sentiment = self._convert_to_sentiment(best_result['label'])
            
            return {
                "original_label": best_result['label'],
                "sentiment": sentiment,
                "score": best_result['score'],
                "confidence": best_result['score'],
                "all_scores": results
            }
        except Exception as e:
            logger.error(f"Erreur lors de l'analyse: {e}")
            return {
                "error": str(e),
                "sentiment": "neutral",
                "score": 0.0,
                "confidence": 0.0
            }
    
    def _convert_to_sentiment(self, label):
        """Convertit le label en sentiment simple"""
        if "1 star" in label or "2 stars" in label:
            return "negative"
        elif "4 stars" in label or "5 stars" in label:
            return "positive"
        else:
            return "neutral"