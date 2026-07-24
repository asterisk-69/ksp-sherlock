from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import date
from app.schemas.common import PaginationMeta

class OfficerOut(BaseModel):
    id: int = Field(..., description="Unique database ID of officer")
    badge_number: str = Field(..., description="Unique badge number of officer")
    full_name: str = Field(..., description="Officer's full name")
    rank: str = Field(..., description="Officer's rank")
    station_id: Optional[int] = Field(None, description="Database ID of the assigned police station")
    station_name: Optional[str] = Field(None, description="Name of the assigned police station")
    district_name: Optional[str] = Field(None, description="Name of the district")

    class Config:
        from_attributes = True

class OfficerCaseStats(BaseModel):
    total_cases: int = Field(..., description="Total FIRs assigned as investigation officer")
    active_cases: int = Field(..., description="Number of active cases (Under Investigation)")
    solved_cases: int = Field(..., description="Number of solved cases (Chargesheeted or Closed)")
    untraced_cases: int = Field(..., description="Number of untraced cases")

class OfficerRecentFIR(BaseModel):
    id: int = Field(..., description="Database ID of FIR")
    fir_number: str = Field(..., description="FIR Number")
    title: str = Field(..., description="FIR Title")
    status: str = Field(..., description="FIR Status")
    incident_date: date = Field(..., description="Date of Incident")

class OfficerStationInfo(BaseModel):
    id: int = Field(..., description="Police station database ID")
    name: str = Field(..., description="Police station name")
    district_name: str = Field(..., description="District name")

class OfficerDetailOut(BaseModel):
    id: int = Field(..., description="Unique database ID of officer")
    badge_number: str = Field(..., description="Badge number")
    full_name: str = Field(..., description="Officer's full name")
    rank: str = Field(..., description="Officer's rank")
    station: Optional[OfficerStationInfo] = Field(None, description="Assigned police station details")
    case_stats: OfficerCaseStats = Field(..., description="Case handling statistics")
    recent_firs: List[OfficerRecentFIR] = Field(..., description="List of recent cases handled by the officer")

    class Config:
        from_attributes = True

class OfficerListResponse(BaseModel):
    items: List[OfficerOut] = Field(..., description="List of paginated officers")
    meta: PaginationMeta = Field(..., description="Pagination metadata")

