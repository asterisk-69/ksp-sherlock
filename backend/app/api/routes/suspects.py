from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.suspect import SuspectService

router = APIRouter(prefix="/suspects", tags=["Suspect Profiles"])

@router.get("")
def read_suspects(
    q: str = Query(None, description="Search suspect by name"),
    limit: int = Query(50, ge=1, le=100, description="Page size limit"),
    db: Session = Depends(get_db)
):
    """
    Get a list of suspects with their calculated Risk Scores and Levels, sorted by Risk Score descending.
    """
    return SuspectService.get_suspects_list(db, search=q, limit=limit)

@router.get("/{id}")
def read_suspect_detail(id: int, db: Session = Depends(get_db)):
    """
    Get full profile details of a suspect by ID, including offense timeline, operated districts, and known associates.
    """
    detail = SuspectService.get_suspect_detail(db, suspect_id=id)
    if not detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Suspect with ID {id} not found."
        )
    return detail
