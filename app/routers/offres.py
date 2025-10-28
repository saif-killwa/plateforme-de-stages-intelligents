# app/routers/offres.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from .. import crud, schemas
from ..database import get_db

router = APIRouter(
    prefix="/offres",
    tags=["offres"]
)

@router.post("/", response_model=schemas.OffreResponse, status_code=201)
def creer_offre(offre: schemas.OffreCreate, db: Session = Depends(get_db)):
    """Créer une nouvelle offre de stage (avec résumé IA automatique)"""
    return crud.create_offre(db, offre)

@router.get("/", response_model=List[schemas.OffreResponse])
def lister_offres(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Lister toutes les offres de stage"""
    return crud.get_offres(db, skip=skip, limit=limit)

@router.get("/search", response_model=List[schemas.OffreResponse])
def rechercher_offres(
    q: str = Query(..., min_length=2),
    db: Session = Depends(get_db)
):
    """Rechercher des offres par mots-clés"""
    return crud.search_offres(db, q)

@router.get("/{offre_id}", response_model=schemas.OffreResponse)
def get_offre(offre_id: str, db: Session = Depends(get_db)):
    """Récupérer une offre spécifique"""
    offre = crud.get_offre(db, offre_id)
    if not offre:
        raise HTTPException(status_code=404, detail="Offre non trouvée")
    return offre

@router.patch("/{offre_id}", response_model=schemas.OffreResponse)
def modifier_offre(
    offre_id: UUID,
    offre_update: schemas.OffreUpdate,
    db: Session = Depends(get_db)
):
    """Modifier une offre existante"""
    offre = crud.update_offre(db, offre_id, offre_update)
    if not offre:
        raise HTTPException(status_code=404, detail="Offre non trouvée")
    return offre

@router.delete("/{offre_id}", status_code=204)
def supprimer_offre(offre_id: UUID, db: Session = Depends(get_db)):
    """Supprimer une offre"""
    success = crud.delete_offre(db, offre_id)
    if not success:
        raise HTTPException(status_code=404, detail="Offre non trouvée")
    return None