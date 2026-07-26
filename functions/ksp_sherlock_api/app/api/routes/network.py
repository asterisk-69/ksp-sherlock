from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.network_analysis import NetworkAnalysisService

router = APIRouter(prefix="/network", tags=["Network Analysis"])

@router.get("/graph")
def get_network_graph(
    limit: int = Query(100, ge=1, le=500, description="Limit of FIR cases to retrieve for network visualization"),
    db: Session = Depends(get_db)
):
    """
    Get graph data (nodes and edges) representing District, Station, Officer, FIR, Suspect, and Victim relationships.
    """
    return NetworkAnalysisService.get_network_graph(db, limit=limit)
