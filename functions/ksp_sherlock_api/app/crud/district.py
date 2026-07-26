from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import District, FIR, PoliceStation, Officer, CrimeType

def get_districts(db: Session) -> List[District]:
    """
    Retrieve all police districts.
    """
    return db.query(District).order_by(District.name.asc()).all()

def get_district_stats(db: Session, district_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve statistics for a specific district:
    Total cases, solve rate, active stations/officers, status and crime category breakdowns.
    """
    district = db.query(District).filter(District.id == district_id).first()
    if not district:
        return None
        
    total_firs = db.query(FIR).filter(FIR.district_id == district_id).count()
    
    solved_firs = db.query(FIR).filter(
        FIR.district_id == district_id,
        FIR.status.in_(["Chargesheeted", "Closed"])
    ).count()
    
    solve_rate = round((solved_firs / total_firs) * 100, 2) if total_firs > 0 else 0.0
    
    stations_count = db.query(PoliceStation).filter(PoliceStation.district_id == district_id).count()
    
    officers_count = (
        db.query(Officer)
        .join(PoliceStation, Officer.station_id == PoliceStation.id)
        .filter(PoliceStation.district_id == district_id)
        .count()
    )
    
    status_raw = (
        db.query(FIR.status, func.count(FIR.id))
        .filter(FIR.district_id == district_id)
        .group_by(FIR.status)
        .all()
    )
    status_counts = {status: count for status, count in status_raw}
    for s in ["Chargesheeted", "Closed", "Under Investigation", "Untraced"]:
        if s not in status_counts:
            status_counts[s] = 0
            
    crime_cat_raw = (
        db.query(CrimeType.category, func.count(FIR.id))
        .join(FIR, FIR.crime_type_id == CrimeType.id)
        .filter(FIR.district_id == district_id)
        .group_by(CrimeType.category)
        .all()
    )
    crime_category_counts = {cat: count for cat, count in crime_cat_raw}
    
    return {
        "district_id": district.id,
        "district_name": district.name,
        "total_firs": total_firs,
        "solved_firs": solved_firs,
        "solve_rate": solve_rate,
        "police_stations_count": stations_count,
        "officers_count": officers_count,
        "status_counts": status_counts,
        "crime_category_counts": crime_category_counts
    }

def get_all_district_stats(db: Session) -> List[Dict[str, Any]]:
    """
    Retrieve statistics for all districts.
    """
    districts = get_districts(db)
    results = []
    for d in districts:
        stats = get_district_stats(db, d.id)
        if stats:
            results.append(stats)
    return results
