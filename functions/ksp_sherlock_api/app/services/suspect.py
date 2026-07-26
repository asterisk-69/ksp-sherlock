import datetime
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from app.models import Suspect, FIR, CrimeType, District

class SuspectService:
    @staticmethod
    def get_suspects_list(db: Session, search: str = None, limit: int = 50):
        # Retrieve suspects with joined FIRs to prevent N+1 queries
        if search:
            query = db.query(Suspect).options(
                joinedload(Suspect.firs).joinedload(FIR.crime_type),
                joinedload(Suspect.firs).joinedload(FIR.district)
            ).filter(Suspect.name.ilike(f"%{search}%"))
            suspects = query.all()
        else:
            from app.models.junctions import fir_suspects
            # Limit to 500 candidates since only 480 suspects have >= 2 FIRs and only they can reach score >= 75
            subq = (
                db.query(fir_suspects.c.suspect_id, func.count(fir_suspects.c.fir_id).label("c"))
                .group_by(fir_suspects.c.suspect_id)
                .order_by(func.count(fir_suspects.c.fir_id).desc())
                .limit(500)
                .subquery()
            )
            suspects = (
                db.query(Suspect)
                .join(subq, Suspect.id == subq.c.suspect_id)
                .options(
                    joinedload(Suspect.firs).joinedload(FIR.crime_type),
                    joinedload(Suspect.firs).joinedload(FIR.district)
                )
                .all()
            )
        
        # Calculate risk scores
        results = []
        latest_date = db.query(func.max(FIR.incident_date)).scalar() or datetime.date(2026, 7, 24)
        
        for s in suspects:
            total_firs = len(s.firs)
            if total_firs == 0:
                continue
                
            districts = set()
            violent_count = 0
            recent_active = False
            
            for f in s.firs:
                districts.add(f.district_id)
                if f.crime_type.category == "Violent Crimes":
                    violent_count += 1
                if (latest_date - f.incident_date).days <= 180:
                    recent_active = True
                    
            # Formula: weights for Repeat counts, Districts, Violence, and Recency
            fir_score = min(total_firs * 25, 45)
            dist_score = min(len(districts) * 15, 20)
            violent_score = min(violent_count * 20, 20)
            recent_score = 15 if recent_active else 0
            
            risk_score = min(fir_score + dist_score + violent_score + recent_score, 100)
            
            if risk_score < 30:
                level = "LOW"
            elif risk_score < 60:
                level = "MEDIUM"
            elif risk_score < 85:
                level = "HIGH"
            else:
                level = "CRITICAL"
                
            results.append({
                "id": s.id,
                "name": s.name,
                "gender": s.gender,
                "age": s.age,
                "status": s.status,
                "total_firs": total_firs,
                "risk_score": risk_score,
                "risk_level": level,
                "district_count": len(districts)
            })
            
        # First sort by ID to establish insertion/ID order tie-breaker
        results.sort(key=lambda x: x["id"])
        # Then stable sort by risk score descending to highlight highest risk offenders
        results.sort(key=lambda x: x["risk_score"], reverse=True)
        return results[:limit]

    @staticmethod
    def get_suspect_detail(db: Session, suspect_id: int):
        s = (
            db.query(Suspect)
            .options(
                joinedload(Suspect.firs).joinedload(FIR.district),
                joinedload(Suspect.firs).joinedload(FIR.station),
                joinedload(Suspect.firs).joinedload(FIR.crime_type),
                joinedload(Suspect.firs).joinedload(FIR.officer)
            )
            .filter(Suspect.id == suspect_id)
            .first()
        )
        if not s:
            return None
            
        latest_date = db.query(func.max(FIR.incident_date)).scalar() or datetime.date(2026, 7, 24)
        
        districts = set()
        stations = set()
        crime_categories = {}
        violent_count = 0
        recent_active = False
        timeline = []
        
        for f in s.firs:
            districts.add(f.district.name)
            stations.add(f.station.name)
            
            cat = f.crime_type.category
            crime_categories[cat] = crime_categories.get(cat, 0) + 1
            if cat == "Violent Crimes":
                violent_count += 1
                
            if (latest_date - f.incident_date).days <= 180:
                recent_active = True
                
            timeline.append({
                "fir_id": f.id,
                "fir_number": f.fir_number,
                "title": f.title,
                "incident_date": str(f.incident_date),
                "status": f.status,
                "district": f.district.name,
                "station": f.station.name,
                "crime_type": f.crime_type.name,
                "officer_name": f.officer.full_name if f.officer else "Unassigned"
            })
            
        timeline.sort(key=lambda x: x["incident_date"], reverse=True)
        
        total_firs = len(s.firs)
        fir_score = min(total_firs * 25, 45)
        dist_score = min(len(districts) * 15, 20)
        violent_score = min(violent_count * 20, 20)
        recent_score = 15 if recent_active else 0
        risk_score = min(fir_score + dist_score + violent_score + recent_score, 100)
        
        if risk_score < 30:
            level = "LOW"
        elif risk_score < 60:
            level = "MEDIUM"
        elif risk_score < 85:
            level = "HIGH"
        else:
            level = "CRITICAL"
            
        # Get known associates (other suspects from the same cases)
        fir_ids = [f.id for f in s.firs]
        associates = []
        if fir_ids:
            from app.models.junctions import fir_suspects
            co_suspects = (
                db.query(Suspect)
                .join(fir_suspects, fir_suspects.c.suspect_id == Suspect.id)
                .filter(fir_suspects.c.fir_id.in_(fir_ids))
                .filter(Suspect.id != s.id)
                .distinct()
                .all()
            )
            for cs in co_suspects:
                associates.append({
                    "id": cs.id,
                    "name": cs.name,
                    "status": cs.status
                })
                
        return {
            "id": s.id,
            "name": s.name,
            "gender": s.gender,
            "age": s.age,
            "status": s.status,
            "total_firs": total_firs,
            "risk_score": risk_score,
            "risk_level": level,
            "districts": list(districts),
            "police_stations": list(stations),
            "crime_category_distribution": [
                {"category": cat, "count": count} for cat, count in crime_categories.items()
            ],
            "timeline": timeline,
            "known_associates": associates
        }
