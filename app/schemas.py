# app/schemas.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from uuid import UUID

class OffreBase(BaseModel):
    titre: str = Field(..., min_length=5, max_length=200)
    entreprise: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=50)
    duree: Optional[str] = None
    localisation: Optional[str] = None
    domaine: Optional[str] = None

class OffreCreate(OffreBase):
    pass

class OffreUpdate(BaseModel):
    titre: Optional[str] = None
    entreprise: Optional[str] = None
    description: Optional[str] = None
    duree: Optional[str] = None
    localisation: Optional[str] = None
    domaine: Optional[str] = None
    actif: Optional[bool] = None

class OffreResponse(OffreBase):
    id: str
    resume: Optional[str] = None
    actif: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True