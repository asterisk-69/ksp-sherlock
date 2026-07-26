from typing import Dict
from pydantic import BaseModel, Field

class DistrictOut(BaseModel):
    id: int = Field(..., description="Unique database ID of district")
    name: str = Field(..., description="Name of the police district in Karnataka")

    class Config:
        from_attributes = True

class DistrictStats(BaseModel):
    district_id: int = Field(..., description="Database ID of the district")
    district_name: str = Field(..., description="Name of the district")
    total_firs: int = Field(..., description="Total FIRs registered in this district")
    solved_firs: int = Field(..., description="Solved FIRs (Chargesheeted or Closed)")
    solve_rate: float = Field(..., description="Percentage of FIRs solved (solved / total)")
    police_stations_count: int = Field(..., description="Number of police stations in this district")
    officers_count: int = Field(..., description="Number of officers assigned to this district")
    status_counts: Dict[str, int] = Field(..., description="FIR count grouped by status")
    crime_category_counts: Dict[str, int] = Field(..., description="FIR count grouped by crime category")
