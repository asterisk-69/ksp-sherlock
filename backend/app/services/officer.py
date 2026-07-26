from typing import Optional
from sqlalchemy.orm import Session
from app.crud import officer as crud_officer

class OfficerService:
    @staticmethod
    def get_officers(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        station_id: Optional[int] = None,
        district_id: Optional[int] = None,
        rank: Optional[str] = None,
        search: Optional[str] = None
    ):
        """Get paginated list of officers with query filters."""
        items, total_items = crud_officer.get_officers_paginated(
            db,
            page=page,
            page_size=page_size,
            station_id=station_id,
            district_id=district_id,
            rank=rank,
            search=search
        )
        total_pages = (total_items + page_size - 1) // page_size if total_items > 0 else 0
        
        return {
            "items": items,
            "meta": {
                "page": page,
                "page_size": page_size,
                "total_items": total_items,
                "total_pages": total_pages
            }
        }
        
    @staticmethod
    def get_officer_detail(db: Session, officer_id: int):
        """Get full details and assignment stats of a specific officer. Returns None if not found."""
        return crud_officer.get_officer_detail(db, officer_id)
