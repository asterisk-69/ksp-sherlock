from sqlalchemy.orm import Session
from app.crud import crime_type as crud_crime_type

class CrimeTypeService:
    @staticmethod
    def get_all_crime_types(db: Session):
        """Get list of all crime types."""
        return crud_crime_type.get_crime_types(db)
        
    @staticmethod
    def get_crime_type_stats(db: Session, crime_type_id: int):
        """Get statistics for a specific crime type. Returns None if not found."""
        return crud_crime_type.get_crime_type_stats(db, crime_type_id)
        
    @staticmethod
    def get_all_crime_types_stats(db: Session):
        """Get general statistics across all crime types."""
        return crud_crime_type.get_all_crime_type_stats(db)
