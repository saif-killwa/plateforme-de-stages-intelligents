from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import Config
from contextlib import contextmanager

# Créer l'engine SQLAlchemy
engine = create_engine(
    Config.SQLALCHEMY_DATABASE_URI,
    connect_args={"check_same_thread": False}  # Nécessaire pour SQLite
)

# Créer une session locale
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles
Base = declarative_base()

# Fonction pour obtenir une session de base de données
def get_db():
    db = SessionLocal()
    try:
        yield db # permet d’utiliser db dans un with ou dans FastAPI/Flask.
    finally:
        db.close() #ferme la session automatiquement après usage.


@contextmanager
def get_db_context():
    """Context manager pour gérer automatiquement la fermeture des connexions DB.

    Usage:
        with get_db_context() as db:
            ...

    Il fait commit() automatiquement si le bloc se termine sans exception,
    rollback() en cas d'exception, et ferme la session dans tous les cas.
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# Fonction pour initialiser la base de données
def init_db():
    """Créer toutes les tables"""
    Base.metadata.create_all(bind=engine)
    print("✅ Base de données initialisée!")