from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from app.models import FIR, District, PoliceStation, Officer, Suspect, Victim, Evidence, CrimeType

def get_dashboard_summary(db: Session):
    """
    Retrieve counts of all entities, status breakdowns of FIRs and suspects.
    """
    total_firs = db.query(FIR).count()
    
    status_counts_raw = db.query(FIR.status, func.count(FIR.id)).group_by(FIR.status).all()
    status_counts = {status: count for status, count in status_counts_raw}
    
    total_districts = db.query(District).count()
    total_police_stations = db.query(PoliceStation).count()
    total_officers = db.query(Officer).count()
    
    total_suspects = db.query(Suspect).count()
    suspect_status_counts_raw = db.query(Suspect.status, func.count(Suspect.id)).group_by(Suspect.status).all()
    suspect_status_counts = {status: count for status, count in suspect_status_counts_raw}
    
    total_victims = db.query(Victim).count()
    total_evidence = db.query(Evidence).count()
    
    # Fill in missing statuses with 0 counts for consistency
    all_fir_statuses = ["Chargesheeted", "Closed", "Under Investigation", "Untraced"]
    for status in all_fir_statuses:
        if status not in status_counts:
            status_counts[status] = 0
            
    all_suspect_statuses = ["Absconding", "Arrested", "Released on Bail", "Under Investigation"]
    for status in all_suspect_statuses:
        if status not in suspect_status_counts:
            suspect_status_counts[status] = 0
            
    return {
        "total_firs": total_firs,
        "status_counts": status_counts,
        "total_districts": total_districts,
        "total_police_stations": total_police_stations,
        "total_officers": total_officers,
        "total_suspects": total_suspects,
        "suspect_status_counts": suspect_status_counts,
        "total_victims": total_victims,
        "total_evidence": total_evidence
    }

def get_dashboard_trends(db: Session):
    """
    Retrieve FIR trends grouped by year-month of incident_date.
    """
    month_field = func.strftime("%Y-%m", FIR.incident_date)
    trends_raw = (
        db.query(month_field, func.count(FIR.id))
        .group_by(month_field)
        .order_by(month_field.asc())
        .all()
    )
    return [{"month": month, "count": count} for month, count in trends_raw if month is not None]

def get_crime_distribution(db: Session):
    """
    Retrieve breakdown of crimes by broad category and top 10 specific crime types.
    """
    total_firs = db.query(FIR).count() or 1
    
    category_counts_raw = (
        db.query(CrimeType.category, func.count(FIR.id))
        .join(FIR, FIR.crime_type_id == CrimeType.id)
        .group_by(CrimeType.category)
        .all()
    )
    
    by_category = []
    for cat, count in category_counts_raw:
        by_category.append({
            "category": cat,
            "count": count,
            "percentage": round((count / total_firs) * 100, 2)
        })
        
    top_crime_types_raw = (
        db.query(CrimeType.name, CrimeType.category, func.count(FIR.id))
        .join(FIR, FIR.crime_type_id == CrimeType.id)
        .group_by(CrimeType.name, CrimeType.category)
        .order_by(func.count(FIR.id).desc())
        .limit(10)
        .all()
    )
    
    top_crime_types = [
        {"name": name, "category": cat, "count": count}
        for name, cat, count in top_crime_types_raw
    ]
    
    return {
        "by_category": by_category,
        "top_crime_types": top_crime_types
    }

def get_recent_firs(db: Session, limit: int = 10):
    """
    Retrieve the 10 most recent FIRs.
    """
    firs = (
        db.query(FIR)
        .options(
            joinedload(FIR.district),
            joinedload(FIR.station),
            joinedload(FIR.crime_type)
        )
        .order_by(FIR.incident_date.desc(), FIR.created_at.desc())
        .limit(limit)
        .all()
    )
    
    result = []
    for f in firs:
        result.append({
            "id": f.id,
            "fir_number": f.fir_number,
            "title": f.title,
            "incident_date": f.incident_date,
            "status": f.status,
            "district": f.district.name,
            "station": f.station.name,
            "crime_type": f.crime_type.name
        })
    return result

def get_district_heatmap(db: Session):
    """
    Retrieve district-wise FIR counts using a single SQL GROUP BY query
    joining District, PoliceStation, and FIR tables, sorted descending.
    """
    results = (
        db.query(District.name.label("district"), func.count(FIR.id).label("crime_count"))
        .select_from(District)
        .join(PoliceStation, PoliceStation.district_id == District.id)
        .join(FIR, FIR.station_id == PoliceStation.id)
        .group_by(District.name)
        .order_by(func.count(FIR.id).desc())
        .all()
    )
    return [{"district": r.district, "crime_count": r.crime_count} for r in results]

def get_time_heatmap(db: Session, district_id: int = None, crime_type_id: int = None, station_id: int = None):
    """
    Retrieve district-wise or filtered crime counts grouped by hour of day.
    """
    hour_field = func.strftime("%H", FIR.incident_time)
    
    query = (
        db.query(
            District.name.label("district_name"),
            District.id.label("district_id"),
            hour_field.label("hour"),
            CrimeType.name.label("crime_type_name"),
            func.count(FIR.id).label("count")
        )
        .select_from(FIR)
        .join(District, FIR.district_id == District.id)
        .join(CrimeType, FIR.crime_type_id == CrimeType.id)
    )
    
    if district_id is not None:
        query = query.filter(District.id == district_id)
    if crime_type_id is not None:
        query = query.filter(FIR.crime_type_id == crime_type_id)
    if station_id is not None:
        query = query.filter(FIR.station_id == station_id)
        
    query = query.group_by(District.id, hour_field, CrimeType.id)
    results = query.all()
    
    # Process results into a structured grid
    # Map key: (district_id, district_name, hour) -> {crime_type_name: count}
    grid = {}
    
    # Also fetch the active districts for completing the grid
    if district_id is not None:
        districts = db.query(District.id, District.name).filter(District.id == district_id).all()
    else:
        districts = db.query(District.id, District.name).all()
        
    for r in results:
        hr = r.hour or "00"
        key = (r.district_id, r.district_name, hr)
        if key not in grid:
            grid[key] = {}
        grid[key][r.crime_type_name] = r.count
        
    heatmap_data = []
    # Fill in all hours (00 to 23) for all queried districts to build a perfect grid
    for d_id, d_name in districts:
        for h in range(24):
            hour_str = f"{h:02d}"
            key = (d_id, d_name, hour_str)
            
            if key in grid:
                crime_counts = grid[key]
                total_count = sum(crime_counts.values())
                dominant_crime = max(crime_counts, key=crime_counts.get)
            else:
                total_count = 0
                dominant_crime = "None"
                
            # Determine intensity
            if total_count == 0:
                intensity = "LOW"
            elif total_count <= 2:
                intensity = "LOW"
            elif total_count <= 5:
                intensity = "MEDIUM"
            elif total_count <= 10:
                intensity = "HIGH"
            else:
                intensity = "CRITICAL"
                
            heatmap_data.append({
                "district": d_name,
                "district_id": d_id,
                "hour": hour_str,
                "count": total_count,
                "dominant_crime_type": dominant_crime,
                "intensity": intensity
            })
            
    return heatmap_data


