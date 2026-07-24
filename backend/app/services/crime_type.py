from sqlalchemy.orm import Session
from app.crud import crime_type as crud_crime_type
from fastapi import HTTPException, status

class CrimeTypeService:
    @staticmethod
    def get_all_crime_types(db: Session):
        """Get list of all crime types."""
        return crud_crime_type.get_crime_types(db)
        
    @staticmethod
    def get_crime_type_stats(db: Session, crime_type_id: int):
        """Get statistics for a specific crime type. Raises 404 if not found."""
        stats = crud_crime_type.get_crime_type_stats(db, crime_type_id)
        if not stats:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Crime Type with ID {crime_type_id} not found"
            )
        return stats
        
    @staticmethod
    def get_all_crime_types_stats(db: Session):
        """Get general statistics across all crime types."""
        return crud_crime_type.get_all_crime_type_stats(db)
