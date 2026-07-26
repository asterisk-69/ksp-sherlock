from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services import DistrictService
from app.schemas import DistrictOut, DistrictStats
from app.models import PoliceStation

router = APIRouter(prefix="/districts", tags=["districts"])

@router.get("", response_model=List[DistrictOut])
def read_districts(db: Session = Depends(get_db)):
    """Retrieve all police districts."""
    return DistrictService.get_all_districts(db)

@router.get("/all-stations")
def read_all_stations(db: Session = Depends(get_db)):
    """Retrieve all police stations across the state."""
    stations = db.query(PoliceStation).order_by(PoliceStation.name.asc()).all()
    return [{"id": s.id, "name": s.name, "district_id": s.district_id} for s in stations]

@router.get("/statistics", response_model=List[DistrictStats])
def read_all_districts_statistics(db: Session = Depends(get_db)):
    """Retrieve statistics for all districts (counts, solve rates, active resources)."""
    return DistrictService.get_all_districts_stats(db)

@router.get("/{id}/statistics", response_model=DistrictStats)
def read_district_statistics(id: int, db: Session = Depends(get_db)):
    """Retrieve detailed statistics for a specific district."""
    return DistrictService.get_district_stats(db, district_id=id)

@router.get("/{id}/stations")
def read_district_stations(id: int, db: Session = Depends(get_db)):
    """Retrieve all police stations inside a specific district."""
    stations = db.query(PoliceStation).filter(PoliceStation.district_id == id).order_by(PoliceStation.name.asc()).all()
    return [{"id": s.id, "name": s.name} for s in stations]

