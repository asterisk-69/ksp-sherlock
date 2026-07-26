from sqlalchemy.orm import Session
from app.crud import district as crud_district

class DistrictService:
    @staticmethod
    def get_all_districts(db: Session):
        """Get list of all districts."""
        return crud_district.get_districts(db)
        
    @staticmethod
    def get_district_stats(db: Session, district_id: int):
        """Get statistics for a specific district. Returns None if not found."""
        return crud_district.get_district_stats(db, district_id)
        
    @staticmethod
    def get_all_districts_stats(db: Session):
        """Get general statistics across all districts."""
        return crud_district.get_all_district_stats(db)
