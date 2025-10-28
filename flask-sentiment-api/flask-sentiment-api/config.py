import os
# Importation de la fonction 'load_dotenv' pour charger les variables depuis un fichier .env
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Modèle de sentiment
    SENTIMENT_MODEL = "nlptown/bert-base-multilingual-uncased-sentiment"
    
    # Base de données
    # On essaie d'abord de lire la variable d'environnement 'DATABASE_URL'
    # Si elle n'existe pas, on utilise par défaut une base SQLite locale nommée 'community.db'
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///./community.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.getenv('DEBUG', 'True') == 'True'
    HOST = '0.0.0.0'
    PORT = 5000

    