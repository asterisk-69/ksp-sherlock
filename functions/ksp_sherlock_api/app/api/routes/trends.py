from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.trend_analysis import TrendAnalysisService

router = APIRouter(prefix="/trends", tags=["Trend Analysis"])

@router.get("/alerts")
def get_trends_alerts(db: Session = Depends(get_db)):
    """
    Automatically detect crime spikes by comparing crime frequencies of the current month vs. the previous month.
    """
    return TrendAnalysisService.get_trends_alerts(db)
