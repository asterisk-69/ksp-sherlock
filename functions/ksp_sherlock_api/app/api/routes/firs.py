from typing import Optional
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services import FIRService
from app.schemas import FIRListResponse, FIRDetailOut

router = APIRouter(prefix="/firs", tags=["firs"])

@router.get("", response_model=FIRListResponse)
def read_firs(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    district_id: Optional[int] = Query(None, description="Filter by district database ID"),
    station_id: Optional[int] = Query(None, description="Filter by police station database ID"),
    crime_type_id: Optional[int] = Query(None, description="Filter by crime type database ID"),
    status: Optional[str] = Query(None, description="Filter by case status"),
    start_date: Optional[date] = Query(None, description="Filter from incident date"),
    end_date: Optional[date] = Query(None, description="Filter up to incident date"),
    search: Optional[str] = Query(None, alias="q", description="Search by FIR number, title, or description"),
    sort_by: str = Query("incident_date", description="Field to sort by (incident_date, created_at, fir_number)"),
    sort_order: str = Query("desc", description="Sort order (asc, desc)"),
    db: Session = Depends(get_db)
):
    """
    Retrieve a paginated list of FIR records.
    Supports filtering by district, station, crime type, status, date ranges, sorting, and free text searching.
    """
    return FIRService.get_firs(
        db=db,
        page=page,
        page_size=page_size,
        district_id=district_id,
        station_id=station_id,
        crime_type_id=crime_type_id,
        status_filter=status,
        start_date=start_date,
        end_date=end_date,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order
    )

@router.get("/{id}", response_model=FIRDetailOut)
def read_fir_detail(id: int, db: Session = Depends(get_db)):
    """
    Retrieve full details of a single FIR by ID.
    Includes related details (victims, suspects, evidence, and officer).
    """
    return FIRService.get_fir_detail(db, fir_id=id)
