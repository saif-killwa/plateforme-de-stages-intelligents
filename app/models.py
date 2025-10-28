# app/models.py
from sqlalchemy import Column, String, Text, Boolean, DateTime, CHAR
from datetime import datetime
import uuid
from .database import Base

class Offre(Base):
    __tablename__ = "offres"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    titre = Column(String(200), nullable=False)
    entreprise = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    resume = Column(Text, nullable=True)
    duree = Column(String(50), nullable=True)
    localisation = Column(String(100), nullable=True)
    domaine = Column(String(100), nullable=True)
    actif = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)