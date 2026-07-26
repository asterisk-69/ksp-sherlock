from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services import DashboardService
from app.schemas import (
    DashboardSummaryResponse,
    DashboardTrendItem,
    DashboardCrimeDistribution,
    DashboardRecentFIR,
    DashboardDistrictHeatmapItem
)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/summary", response_model=DashboardSummaryResponse)
def read_dashboard_summary(db: Session = Depends(get_db)):
    """Get summarized analytics counters for the police network."""
    return DashboardService.get_summary(db)

@router.get("/trends", response_model=List[DashboardTrendItem])
def read_dashboard_trends(db: Session = Depends(get_db)):
    """Get the month-wise trends of registered FIRs."""
    return DashboardService.get_trends(db)

@router.get("/crime-distribution", response_model=DashboardCrimeDistribution)
def read_crime_distribution(db: Session = Depends(get_db)):
    """Get the distribution of crimes by categories and top specific crime types."""
    return DashboardService.get_crime_distribution(db)

@router.get("/recent-firs", response_model=List[DashboardRecentFIR])
def read_recent_firs(db: Session = Depends(get_db)):
    """Get the 10 most recent FIR cases."""
    return DashboardService.get_recent_firs(db)

@router.get("/district-heatmap", response_model=List[DashboardDistrictHeatmapItem])
def read_district_heatmap(db: Session = Depends(get_db)):
    """Get district-wise crime counts for heatmap grid visualization."""
    return DashboardService.get_district_heatmap(db)

@router.get("/time-heatmap")
def read_time_heatmap(
    district_id: int = None,
    crime_type_id: int = None,
    station_id: int = None,
    db: Session = Depends(get_db)
):
    """Get crime counts grouped by hour of day for spatiotemporal heatmap, with multiple filters."""
    return DashboardService.get_time_heatmap(db, district_id=district_id, crime_type_id=crime_type_id, station_id=station_id)


