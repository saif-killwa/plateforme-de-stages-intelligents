# app/crud.py
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc  # ← Ajoute desc aussi
from typing import List, Optional
from . import models, schemas
from .ia_service import ia_service
import logging  # ← AJOUTE CETTE LIGNE

logger = logging.getLogger(__name__)  # ← AJOUTE CETTE LIGNE

def create_offre(db: Session, offre: schemas.OffreCreate) -> models.Offre:
    """Créer une nouvelle offre de stage avec génération automatique du résumé"""
    logger.info(f"Création d'une nouvelle offre: {offre.titre}")
    
    # Générer le résumé avec le titre et l'entreprise pour plus de contexte
    resume = ia_service.generer_resume(
        texte=offre.description,
        titre=offre.titre,
        entreprise=offre.entreprise
    )
    
    db_offre = models.Offre(
        **offre.model_dump(),
        resume=resume
    )
    
    db.add(db_offre)
    db.commit()
    db.refresh(db_offre)
    
    logger.info(f"✅ Offre créée avec succès: {db_offre.id}")
    return db_offre

def get_offre(db: Session, offre_id: str) -> Optional[models.Offre]:
    """Récupérer une offre par son ID"""
    return db.query(models.Offre).filter(models.Offre.id == offre_id).first()

def get_offres(db: Session, skip: int = 0, limit: int = 100) -> List[models.Offre]:
    """Récupérer toutes les offres"""
    return db.query(models.Offre).order_by(desc(models.Offre.created_at)).offset(skip).limit(limit).all()

def update_offre(db: Session, offre_id: str, offre_update: schemas.OffreUpdate) -> Optional[models.Offre]:
    """Mettre à jour une offre"""
    db_offre = get_offre(db, offre_id)
    if not db_offre:
        return None
    
    update_data = offre_update.model_dump(exclude_unset=True)
    
    # Si la description est modifiée, régénérer le résumé
    if "description" in update_data:
        update_data["resume"] = ia_service.generer_resume(
            texte=update_data["description"],
            titre=db_offre.titre,
            entreprise=db_offre.entreprise
        )
    
    for key, value in update_data.items():
        setattr(db_offre, key, value)
    
    db.commit()
    db.refresh(db_offre)
    return db_offre

def delete_offre(db: Session, offre_id: str) -> bool:
    """Supprimer une offre"""
    db_offre = get_offre(db, offre_id)
    if not db_offre:
        return False
    
    db.delete(db_offre)
    db.commit()
    return True

def search_offres(db: Session, query: str) -> List[models.Offre]:
    """Rechercher des offres"""
    return db.query(models.Offre).filter(
        or_(
            models.Offre.titre.ilike(f"%{query}%"),
            models.Offre.entreprise.ilike(f"%{query}%"),
            models.Offre.description.ilike(f"%{query}%"),
            models.Offre.domaine.ilike(f"%{query}%")
        )
    ).order_by(desc(models.Offre.created_at)).all()