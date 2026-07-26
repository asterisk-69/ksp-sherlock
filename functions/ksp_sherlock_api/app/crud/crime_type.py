from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import CrimeType, FIR, District

def get_crime_types(db: Session) -> List[CrimeType]:
    """
    Retrieve all crime types.
    """
    return db.query(CrimeType).order_by(CrimeType.category.asc(), CrimeType.name.asc()).all()

def get_crime_type_stats(db: Session, crime_type_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve statistics for a specific crime type:
    Total cases, status breakdown, and geographical (district) distribution.
    """
    crime_type = db.query(CrimeType).filter(CrimeType.id == crime_type_id).first()
    if not crime_type:
        return None
        
    total_firs = db.query(FIR).filter(FIR.crime_type_id == crime_type_id).count()
    
    status_raw = (
        db.query(FIR.status, func.count(FIR.id))
        .filter(FIR.crime_type_id == crime_type_id)
        .group_by(FIR.status)
        .all()
    )
    status_counts = {status: count for status, count in status_raw}
    for s in ["Chargesheeted", "Closed", "Under Investigation", "Untraced"]:
        if s not in status_counts:
            status_counts[s] = 0
            
    district_raw = (
        db.query(District.name, func.count(FIR.id))
        .join(FIR, FIR.district_id == District.id)
        .filter(FIR.crime_type_id == crime_type_id)
        .group_by(District.name)
        .all()
    )
    district_distribution = {name: count for name, count in district_raw}
    
    return {
        "crime_type_id": crime_type.id,
        "crime_type_name": crime_type.name,
        "category": crime_type.category,
        "total_firs": total_firs,
        "status_counts": status_counts,
        "district_distribution": district_distribution
    }

def get_all_crime_type_stats(db: Session) -> List[Dict[str, Any]]:
    """
    Retrieve statistics for all crime types.
    """
    crime_types = get_crime_types(db)
    results = []
    for ct in crime_types:
        stats = get_crime_type_stats(db, ct.id)
        if stats:
            results.append(stats)
    return results
