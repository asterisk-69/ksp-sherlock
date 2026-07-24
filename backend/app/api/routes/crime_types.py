from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services import CrimeTypeService
from app.schemas import CrimeTypeOut, CrimeTypeStats

router = APIRouter(prefix="/crime-types", tags=["crime-types"])

@router.get("", response_model=List[CrimeTypeOut])
def read_crime_types(db: Session = Depends(get_db)):
    """Retrieve all specific crime types."""
    return CrimeTypeService.get_all_crime_types(db)

@router.get("/statistics", response_model=List[CrimeTypeStats])
def read_all_crime_types_statistics(db: Session = Depends(get_db)):
    """Retrieve statistics for all crime types (case counts, status breakdowns, district distributions)."""
    return CrimeTypeService.get_all_crime_types_stats(db)

@router.get("/{id}/statistics", response_model=CrimeTypeStats)
def read_crime_type_statistics(id: int, db: Session = Depends(get_db)):
    """Retrieve detailed statistics for a specific crime type."""
    return CrimeTypeService.get_crime_type_stats(db, crime_type_id=id)
