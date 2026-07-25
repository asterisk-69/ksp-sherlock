import datetime
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models import FIR, CrimeType, District, PoliceStation

class TrendAnalysisService:
    @staticmethod
    def get_trends_alerts(db: Session):
        # 1. Get the latest incident date in the database
        latest_date = db.query(func.max(FIR.incident_date)).scalar()
        if not latest_date:
            return []

        # 2. Define current and previous month ranges
        current_month_start = latest_date.replace(day=1)
        prev_month_end = current_month_start - datetime.timedelta(days=1)
        prev_month_start = prev_month_end.replace(day=1)

        # 3. Query current month counts by CrimeType & District (explicit joins)
        curr_dist_raw = (
            db.query(
                CrimeType.id.label("crime_type_id"),
                CrimeType.name.label("crime_type_name"),
                District.id.label("district_id"),
                District.name.label("district_name"),
                func.count(FIR.id).label("count")
            )
            .select_from(FIR)
            .join(CrimeType, FIR.crime_type_id == CrimeType.id)
            .join(District, FIR.district_id == District.id)
            .filter(FIR.incident_date >= current_month_start, FIR.incident_date <= latest_date)
            .group_by(CrimeType.id, District.id)
            .all()
        )

        # Query previous month counts by CrimeType & District
        prev_dist_raw = (
            db.query(
                FIR.crime_type_id.label("crime_type_id"),
                District.id.label("district_id"),
                func.count(FIR.id).label("count")
            )
            .select_from(FIR)
            .join(District, FIR.district_id == District.id)
            .filter(FIR.incident_date >= prev_month_start, FIR.incident_date <= prev_month_end)
            .group_by(FIR.crime_type_id, District.id)
            .all()
        )

        # Match in-memory
        prev_dist_map = {(r.crime_type_id, r.district_id): r.count for r in prev_dist_raw}
        alerts = []

        for r in curr_dist_raw:
            curr_count = r.count
            prev_count = prev_dist_map.get((r.crime_type_id, r.district_id), 0)

            # Alert on positive increases
            if curr_count > prev_count and curr_count >= 3:
                # Calculate percentage change
                if prev_count > 0:
                    pct_change = round(((curr_count - prev_count) / prev_count) * 100.0, 1)
                else:
                    pct_change = round(curr_count * 100.0, 1)

                # Severity rules
                if pct_change <= 10.0:
                    severity = "LOW"
                elif pct_change <= 25.0:
                    severity = "MEDIUM"
                elif pct_change <= 50.0:
                    severity = "HIGH"
                else:
                    severity = "CRITICAL"

                # Confidence based on sample size
                total_sample = prev_count + curr_count
                if total_sample < 10:
                    confidence = "LOW"
                elif total_sample < 30:
                    confidence = "MEDIUM"
                else:
                    confidence = "HIGH"

                explanation = (
                    f"{r.crime_type_name} incidents in {r.district_name} increased by {pct_change}%. "
                    f"Previous Month: {prev_count}, Current Month: {curr_count}. "
                    "Likely localized spike requiring additional patrol allocation and targeted surveillance."
                )

                alerts.append({
                    "title": f"{r.crime_type_name} Spike in {r.district_name}",
                    "district": r.district_name,
                    "district_id": r.district_id,
                    "type": r.crime_type_name,
                    "crime_type_id": r.crime_type_id,
                    "previous_count": prev_count,
                    "current_count": curr_count,
                    "change": pct_change,
                    "percentage_change": pct_change,
                    "severity": severity,
                    "confidence": confidence,
                    "direction": "UP",
                    "explanation": explanation
                })

        # 4. Repeat for CrimeType & Station level for high resolution micro-alerts
        curr_station_raw = (
            db.query(
                CrimeType.id.label("crime_type_id"),
                CrimeType.name.label("crime_type_name"),
                PoliceStation.id.label("station_id"),
                PoliceStation.name.label("station_name"),
                District.id.label("district_id"),
                District.name.label("district_name"),
                func.count(FIR.id).label("count")
            )
            .select_from(FIR)
            .join(CrimeType, FIR.crime_type_id == CrimeType.id)
            .join(PoliceStation, FIR.station_id == PoliceStation.id)
            .join(District, PoliceStation.district_id == District.id)
            .filter(FIR.incident_date >= current_month_start, FIR.incident_date <= latest_date)
            .group_by(CrimeType.id, PoliceStation.id)
            .all()
        )

        prev_station_raw = (
            db.query(
                FIR.crime_type_id.label("crime_type_id"),
                FIR.station_id.label("station_id"),
                func.count(FIR.id).label("count")
            )
            .select_from(FIR)
            .filter(FIR.incident_date >= prev_month_start, FIR.incident_date <= prev_month_end)
            .group_by(FIR.crime_type_id, FIR.station_id)
            .all()
        )

        prev_station_map = {(r.crime_type_id, r.station_id): r.count for r in prev_station_raw}

        for r in curr_station_raw:
            curr_count = r.count
            prev_count = prev_station_map.get((r.crime_type_id, r.station_id), 0)

            # Alert on positive increases with threshold
            if curr_count > prev_count and curr_count >= 2:
                if prev_count > 0:
                    pct_change = round(((curr_count - prev_count) / prev_count) * 100.0, 1)
                else:
                    pct_change = round(curr_count * 100.0, 1)

                if pct_change <= 10.0:
                    severity = "LOW"
                elif pct_change <= 25.0:
                    severity = "MEDIUM"
                elif pct_change <= 50.0:
                    severity = "HIGH"
                else:
                    severity = "CRITICAL"

                total_sample = prev_count + curr_count
                if total_sample < 6:
                    confidence = "LOW"
                elif total_sample < 15:
                    confidence = "MEDIUM"
                else:
                    confidence = "HIGH"

                explanation = (
                    f"{r.crime_type_name} cases at {r.station_name} ({r.district_name}) rose by {pct_change}%. "
                    f"Previous Month: {prev_count}, Current Month: {curr_count}. "
                    "Requires deployment of beat officers and localized checkpoint inspections during peak hours."
                )

                alerts.append({
                    "title": f"{r.crime_type_name} Increase at {r.station_name}",
                    "district": r.district_name,
                    "district_id": r.district_id,
                    "station": r.station_name,
                    "station_id": r.station_id,
                    "type": r.crime_type_name,
                    "crime_type_id": r.crime_type_id,
                    "previous_count": prev_count,
                    "current_count": curr_count,
                    "change": pct_change,
                    "percentage_change": pct_change,
                    "severity": severity,
                    "confidence": confidence,
                    "direction": "UP",
                    "explanation": explanation
                })

        # Sort alerts descending by change so high severity ones appear first
        alerts.sort(key=lambda x: x["change"], reverse=True)
        return alerts
