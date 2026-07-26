from typing import Optional, Tuple, List
from datetime import date
from sqlalchemy.orm import Session, joinedload, selectinload
from app.models import FIR

def get_firs_paginated(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    district_id: Optional[int] = None,
    station_id: Optional[int] = None,
    crime_type_id: Optional[int] = None,
    status: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    search: Optional[str] = None,
    sort_by: str = "incident_date",
    sort_order: str = "desc"
) -> Tuple[List[FIR], int]:
    """
    Query database for FIR records applying filters, search keyword, sorting, and pagination.
    """
    query = db.query(FIR)
    
    # Filters
    if district_id is not None:
        query = query.filter(FIR.district_id == district_id)
    if station_id is not None:
        query = query.filter(FIR.station_id == station_id)
    if crime_type_id is not None:
        query = query.filter(FIR.crime_type_id == crime_type_id)
    if status is not None:
        query = query.filter(FIR.status == status)
    if start_date is not None:
        query = query.filter(FIR.incident_date >= start_date)
    if end_date is not None:
        query = query.filter(FIR.incident_date <= end_date)
        
    # Search
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            FIR.fir_number.ilike(search_term) |
            FIR.title.ilike(search_term) |
            FIR.description.ilike(search_term)
        )
        
    # Count total items
    total_items = query.count()
    
    # Sorting
    if sort_by not in ["incident_date", "created_at", "fir_number"]:
        sort_by = "incident_date"
        
    sort_col = getattr(FIR, sort_by)
    if sort_order == "asc":
        query = query.order_by(sort_col.asc())
    else:
        query = query.order_by(sort_col.desc())
        
    # Optimizing queries with joinedload for related objects (1:1 and N:1 relations)
    query = query.options(
        joinedload(FIR.district),
        joinedload(FIR.station),
        joinedload(FIR.crime_type),
        joinedload(FIR.officer)
    )
    
    # Pagination
    offset = (page - 1) * page_size
    items = query.offset(offset).limit(page_size).all()
    
    return items, total_items

def get_fir_by_id(db: Session, fir_id: int) -> Optional[FIR]:
    """
    Retrieve details of a single FIR by database ID.
    Includes related tables (district, station, crime_type, officer, victims, suspects, evidences).
    """
    return (
        db.query(FIR)
        .options(
            joinedload(FIR.district),
            joinedload(FIR.station),
            joinedload(FIR.crime_type),
            joinedload(FIR.officer),
            selectinload(FIR.victims),
            selectinload(FIR.suspects),
            selectinload(FIR.evidences)
        )
        .filter(FIR.id == fir_id)
        .first()
    )
