from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services import OfficerService
from app.schemas import OfficerListResponse, OfficerDetailOut

router = APIRouter(prefix="/officers", tags=["officers"])

@router.get("", response_model=OfficerListResponse)
def read_officers(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    station_id: Optional[int] = Query(None, description="Filter by station database ID"),
    district_id: Optional[int] = Query(None, description="Filter by district database ID"),
    rank: Optional[str] = Query(None, description="Filter by rank of officer"),
    search: Optional[str] = Query(None, alias="q", description="Search by officer name or badge number"),
    db: Session = Depends(get_db)
):
    """Retrieve a paginated list of officers with filter and search capabilities."""
    return OfficerService.get_officers(
        db=db,
        page=page,
        page_size=page_size,
        station_id=station_id,
        district_id=district_id,
        rank=rank,
        search=search
    )

@router.get("/{id}", response_model=OfficerDetailOut)
def read_officer_detail(id: int, db: Session = Depends(get_db)):
    """Retrieve detailed profile and assignments for a single officer."""
    return OfficerService.get_officer_detail(db, officer_id=id)
