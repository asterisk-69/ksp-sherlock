from sqlalchemy.orm import Session, joinedload
from app.models import FIR, District, PoliceStation, Officer, Suspect, Victim, CrimeType

class NetworkAnalysisService:
    @staticmethod
    def get_network_graph(db: Session, limit: int = 100):
        # Fetch the latest FIRs with their relationships to avoid N+1 queries
        firs = (
            db.query(FIR)
            .options(
                joinedload(FIR.district),
                joinedload(FIR.station),
                joinedload(FIR.officer),
                joinedload(FIR.crime_type),
                joinedload(FIR.suspects),
                joinedload(FIR.victims)
            )
            .order_by(FIR.incident_date.desc())
            .limit(limit)
            .all()
        )

        nodes_map = {}
        edges_set = set()

        def add_node(node_id: str, label: str, node_type: str, raw_data: dict = None):
            if node_id not in nodes_map:
                nodes_map[node_id] = {
                    "id": node_id,
                    "label": label,
                    "type": node_type,
                    "data": raw_data or {}
                }

        for fir in firs:
            # Add crime classification
            crime_id = f"crime_{fir.crime_type.id}"
            add_node(crime_id, fir.crime_type.name, "Crime", {
                "category": fir.crime_type.category,
                "id": fir.crime_type.id
            })

            # Add district
            district_id = f"district_{fir.district.id}"
            add_node(district_id, fir.district.name, "District", {
                "id": fir.district.id
            })

            # Add police station
            station_id = f"station_{fir.station.id}"
            add_node(station_id, fir.station.name, "Police Station", {
                "district": fir.district.name,
                "id": fir.station.id,
                "latitude": fir.station.latitude,
                "longitude": fir.station.longitude
            })

            # Add FIR
            fir_node_id = f"fir_{fir.id}"
            add_node(fir_node_id, fir.fir_number, "FIR", {
                "title": fir.title,
                "status": fir.status,
                "date": str(fir.incident_date),
                "time": str(fir.incident_time),
                "id": fir.id,
                "latitude": fir.latitude,
                "longitude": fir.longitude
            })

            # Relationships: Station -> District
            edges_set.add((station_id, district_id, "BELONGS_TO"))
            # Relationships: FIR -> Station
            edges_set.add((fir_node_id, station_id, "REGISTERED_AT"))
            # Relationships: FIR -> District
            edges_set.add((fir_node_id, district_id, "OCCURRED_IN"))
            # Relationships: FIR -> Crime
            edges_set.add((fir_node_id, crime_id, "CLASSIFIED_AS"))

            # Add Officer
            if fir.officer:
                officer_id = f"officer_{fir.officer.id}"
                add_node(officer_id, fir.officer.full_name, "Officer", {
                    "badge": fir.officer.badge_number,
                    "rank": fir.officer.rank,
                    "id": fir.officer.id
                })
                # Relationships
                edges_set.add((officer_id, station_id, "ASSIGNED_TO"))
                edges_set.add((officer_id, fir_node_id, "INVESTIGATING"))

            # Add Suspects
            for suspect in fir.suspects:
                sus_id = f"suspect_{suspect.id}"
                add_node(sus_id, suspect.name, "Suspect", {
                    "gender": suspect.gender,
                    "age": suspect.age,
                    "status": suspect.status,
                    "id": suspect.id
                })
                # Relationships
                edges_set.add((sus_id, fir_node_id, "SUSPECT_IN"))

            # Add Victims
            for victim in fir.victims:
                vic_id = f"victim_{victim.id}"
                add_node(vic_id, victim.name, "Victim", {
                    "gender": victim.gender,
                    "age": victim.age,
                    "id": victim.id
                })
                # Relationships
                edges_set.add((vic_id, fir_node_id, "VICTIM_IN"))

        edges = [
            {"source": source, "target": target, "relationship": rel}
            for source, target, rel in edges_set
        ]

        return {
            "nodes": list(nodes_map.values()),
            "edges": edges
        }
