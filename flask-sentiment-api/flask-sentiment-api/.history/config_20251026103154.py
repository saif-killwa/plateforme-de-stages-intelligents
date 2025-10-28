import os

class Config:
    # Modèle à utiliser
    SENTIMENT_MODEL = "nlptown/bert-base-multilingual-uncased-sentiment"
    
    # Configuration Flask
    DEBUG = True
    HOST = '0.0.0.0'
    PORT = 5000