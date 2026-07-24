from typing import Dict
from pydantic import BaseModel, Field

class CrimeTypeOut(BaseModel):
    id: int = Field(..., description="Unique database ID of crime type")
    name: str = Field(..., description="Name of the specific crime type")
    category: str = Field(..., description="Broad category of the crime (e.g. Cyber Crimes, Violent Crimes)")

    class Config:
        from_attributes = True

class CrimeTypeStats(BaseModel):
    crime_type_id: int = Field(..., description="Database ID of the crime type")
    crime_type_name: str = Field(..., description="Name of the crime type")
    category: str = Field(..., description="Broad category name")
    total_firs: int = Field(..., description="Total FIRs registered with this crime type")
    status_counts: Dict[str, int] = Field(..., description="FIR count grouped by status")
    district_distribution: Dict[str, int] = Field(..., description="FIR count grouped by district name")
