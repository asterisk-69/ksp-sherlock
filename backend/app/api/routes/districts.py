from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services import DistrictService
from app.schemas import DistrictOut, DistrictStats

router = APIRouter(prefix="/districts", tags=["districts"])

@router.get("", response_model=List[DistrictOut])
def read_districts(db: Session = Depends(get_db)):
    """Retrieve all police districts."""
    return DistrictService.get_all_districts(db)

@router.get("/statistics", response_model=List[DistrictStats])
def read_all_districts_statistics(db: Session = Depends(get_db)):
    """Retrieve statistics for all districts (counts, solve rates, active resources)."""
    return DistrictService.get_all_districts_stats(db)

@router.get("/{id}/statistics", response_model=DistrictStats)
def read_district_statistics(id: int, db: Session = Depends(get_db)):
    """Retrieve detailed statistics for a specific district."""
    return DistrictService.get_district_stats(db, district_id=id)
