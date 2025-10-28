import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Modèle de sentiment
    SENTIMENT_MODEL = "nlptown/bert-base-multilingual-uncased-sentiment"
    
    # Base de données
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///./community.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.getenv('DEBUG', 'True') == 'True'
    HOST = '0.0.0.0'
    PORT = 5000