from transformers import pipeline
from config import Config
import logging
# Création d'un logger pour enregistrer des messages spécifiques à cette classe/fichier
logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    _instance = None  # Instance unique de la classe (singleton)
    _pipeline = None # Pipeline Hugging Face pour l'analyse de sentiment
    
     # Méthode spéciale pour créer une seule instance
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SentimentAnalyzer, cls).__new__(cls)
            cls._instance._initialize_model()
        return cls._instance
    
     # Initialisation du modèle
    def _initialize_model(self):
        """Initialise le modèle une seule fois"""
        try:
            logger.info("Chargement du modèle de sentiment...")
            # Création du pipeline Hugging Face pour l'analyse de sentiment
            self._pipeline = pipeline(
                "sentiment-analysis",# Type de tâche NLP
                model=Config.SENTIMENT_MODEL,
                top_k=None
            )
            logger.info("Modèle chargé avec succès!")
        except Exception as e:
            logger.error(f"Erreur lors du chargement du modèle: {e}")
            raise
    
    # Méthode pour analyser un texte
    def analyze_text(self, text):
        """Analyse le sentiment d'un texte"""
          # Vérifie si le texte est vide ou ne contient que des espaces
        if not text or len(text.strip()) == 0:
            return {
                "error": "Texte vide",
                "sentiment": "neutral",
                "score": 0.0,
                "confidence": 0.0
            }
        
        try:
            text = text[:500]
            results = self._pipeline(text)[0] # On récupère le premier résultat (meilleur)
            best_result = max(results, key=lambda x: x['score']) # Sélectionne le score le plus élevé parmi tous les résultats possibles
            sentiment = self._convert_to_sentiment(best_result['label'])# Convertit le label du modèle en sentiment simple (positive/negative/neutral)
            
            return {
                "original_label": best_result['label'],# Label brut du modèle (ex: "4 stars")
                "sentiment": sentiment, # Label converti (positive/negative/neutral)
                "score": best_result['score'],# Score du modèle (probabilité)
                "confidence": best_result['score'], # Même score utilisé comme confiance
                "all_scores": results # Tous les scores renvoyés par le modèle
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