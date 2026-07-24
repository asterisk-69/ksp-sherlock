from typing import Optional
from datetime import date
from sqlalchemy.orm import Session
from app.crud import fir as crud_fir
from fastapi import HTTPException, status

class FIRService:
    @staticmethod
    def get_firs(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        district_id: Optional[int] = None,
        station_id: Optional[int] = None,
        crime_type_id: Optional[int] = None,
        status_filter: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        search: Optional[str] = None,
        sort_by: str = "incident_date",
        sort_order: str = "desc"
    ):
        """
        Business logic to retrieve paginated FIRs with filtering, searching, and sorting.
        """
        items, total_items = crud_fir.get_firs_paginated(
            db,
            page=page,
            page_size=page_size,
            district_id=district_id,
            station_id=station_id,
            crime_type_id=crime_type_id,
            status=status_filter,
            start_date=start_date,
            end_date=end_date,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order
        )
        
        total_pages = (total_items + page_size - 1) // page_size if total_items > 0 else 0
        
        result_items = []
        for o in items:
            result_items.append({
                "id": o.id,
                "fir_number": o.fir_number,
                "title": o.title,
                "incident_date": o.incident_date,
                "incident_time": o.incident_time,
                "status": o.status,
                "district_name": o.district.name if o.district else "",
                "station_name": o.station.name if o.station else "",
                "crime_type_name": o.crime_type.name if o.crime_type else "",
                "officer_name": o.officer.full_name if o.officer else None
            })
            
        return {
            "items": result_items,
            "meta": {
                "page": page,
                "page_size": page_size,
                "total_items": total_items,
                "total_pages": total_pages
            }
        }
        
    @staticmethod
    def get_fir_detail(db: Session, fir_id: int):
        """
        Business logic to retrieve full FIR details by database ID.
        Raises 404 error if not found.
        """
        fir = crud_fir.get_fir_by_id(db, fir_id)
        if not fir:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"FIR record with ID {fir_id} not found"
            )
        return fir
