from typing import Optional, Tuple, List, Dict, Any
from sqlalchemy.orm import Session, joinedload, contains_eager
from app.models import Officer, PoliceStation, District, FIR

def get_officers_paginated(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    station_id: Optional[int] = None,
    district_id: Optional[int] = None,
    rank: Optional[str] = None,
    search: Optional[str] = None
) -> Tuple[List[Dict[str, Any]], int]:
    """
    Query database for officers with filters, pagination, and outer joining related stations and districts.
    """
    query = db.query(Officer)
    
    # Outer join up front so filters and eager loading reuse the same table references
    query = query.outerjoin(PoliceStation, Officer.station_id == PoliceStation.id).outerjoin(
        District, PoliceStation.district_id == District.id
    )
    
    # Apply filters
    if station_id is not None:
        query = query.filter(Officer.station_id == station_id)
        
    if district_id is not None:
        query = query.filter(PoliceStation.district_id == district_id)
        
    if rank is not None:
        query = query.filter(Officer.rank == rank)
        
    # Search officer name or badge number
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            Officer.full_name.ilike(search_term) |
            Officer.badge_number.ilike(search_term)
        )
        
    total_items = query.count()
    
    # Use contains_eager to map the joined tables directly to the relationships
    query = query.options(
        contains_eager(Officer.station).contains_eager(PoliceStation.district)
    )

    
    # Apply pagination
    offset = (page - 1) * page_size
    items = query.offset(offset).limit(page_size).all()
    
    # Format according to OfficerOut schema
    result = []
    for o in items:
        result.append({
            "id": o.id,
            "badge_number": o.badge_number,
            "full_name": o.full_name,
            "rank": o.rank,
            "station_id": o.station_id,
            "station_name": o.station.name if o.station else None,
            "district_name": o.station.district.name if (o.station and o.station.district) else None
        })
        
    return result, total_items

def get_officer_detail(db: Session, officer_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve details of a single officer:
    Full profile, assignment statistics (total, active, solved, untraced cases), and recent cases.
    """
    officer = (
        db.query(Officer)
        .options(
            joinedload(Officer.station).joinedload(PoliceStation.district)
        )
        .filter(Officer.id == officer_id)
        .first()
    )
    if not officer:
        return None
        
    # Retrieve assignment case counts
    total_cases = db.query(FIR).filter(FIR.officer_id == officer_id).count()
    active_cases = db.query(FIR).filter(FIR.officer_id == officer_id, FIR.status == "Under Investigation").count()
    solved_cases = db.query(FIR).filter(
        FIR.officer_id == officer_id,
        FIR.status.in_(["Chargesheeted", "Closed"])
    ).count()
    untraced_cases = db.query(FIR).filter(FIR.officer_id == officer_id, FIR.status == "Untraced").count()
    
    case_stats = {
        "total_cases": total_cases,
        "active_cases": active_cases,
        "solved_cases": solved_cases,
        "untraced_cases": untraced_cases
    }
    
    # Retrieve 5 most recent cases
    recent_firs_raw = (
        db.query(FIR)
        .filter(FIR.officer_id == officer_id)
        .order_by(FIR.incident_date.desc(), FIR.created_at.desc())
        .limit(5)
        .all()
    )
    recent_firs = [
        {
            "id": f.id,
            "fir_number": f.fir_number,
            "title": f.title,
            "status": f.status,
            "incident_date": f.incident_date
        }
        for f in recent_firs_raw
    ]
    
    station_info = None
    if officer.station:
        station_info = {
            "id": officer.station.id,
            "name": officer.station.name,
            "district_name": officer.station.district.name if officer.station.district else ""
        }
        
    return {
        "id": officer.id,
        "badge_number": officer.badge_number,
        "full_name": officer.full_name,
        "rank": officer.rank,
        "station": station_info,
        "case_stats": case_stats,
        "recent_firs": recent_firs
    }
