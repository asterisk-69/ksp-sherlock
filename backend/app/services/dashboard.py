from sqlalchemy.orm import Session
from app.crud import dashboard as crud_dashboard

class DashboardService:
    @staticmethod
    def get_summary(db: Session):
        """Get summary analytics counters for the dashboard."""
        return crud_dashboard.get_dashboard_summary(db)
        
    @staticmethod
    def get_trends(db: Session):
        """Get monthly FIR trends."""
        return crud_dashboard.get_dashboard_trends(db)
        
    @staticmethod
    def get_crime_distribution(db: Session):
        """Get distribution of crimes by categories and top specific crime types."""
        return crud_dashboard.get_crime_distribution(db)
        
    @staticmethod
    def get_recent_firs(db: Session, limit: int = 10):
        """Get most recent FIRs."""
        return crud_dashboard.get_recent_firs(db, limit=limit)

    @staticmethod
    def get_district_heatmap(db: Session):
        """Get district-wise crime counts for heatmap visualization."""
        return crud_dashboard.get_district_heatmap(db)

