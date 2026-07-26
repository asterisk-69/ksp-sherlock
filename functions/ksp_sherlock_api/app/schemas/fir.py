from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import date, time, datetime
from app.schemas.common import PaginationMeta
from app.schemas.district import DistrictOut
from app.schemas.crime_type import CrimeTypeOut

class FIRMinOut(BaseModel):
    id: int = Field(..., description="Unique database ID of FIR")
    fir_number: str = Field(..., description="Official FIR registration number")
    title: str = Field(..., description="Brief title of the case")
    incident_date: date = Field(..., description="Date of the incident")
    incident_time: time = Field(..., description="Time of the incident")
    status: str = Field(..., description="Current status of the case")
    district_name: str = Field(..., description="Name of the district")
    station_name: str = Field(..., description="Name of the police station")
    crime_type_name: str = Field(..., description="Name of the crime type")
    officer_name: Optional[str] = Field(None, description="Name of the assigned investigation officer")

    class Config:
        from_attributes = True

class FIRListResponse(BaseModel):
    items: List[FIRMinOut] = Field(..., description="List of paginated FIRs")
    meta: PaginationMeta = Field(..., description="Pagination metadata")

class VictimOut(BaseModel):
    id: int = Field(..., description="Unique database ID of victim")
    name: str = Field(..., description="Name of victim")
    gender: str = Field(..., description="Gender of victim")
    age: Optional[int] = Field(None, description="Age of victim")

    class Config:
        from_attributes = True

class SuspectOut(BaseModel):
    id: int = Field(..., description="Unique database ID of suspect")
    name: str = Field(..., description="Name of suspect")
    gender: str = Field(..., description="Gender of suspect")
    age: Optional[int] = Field(None, description="Age of suspect")
    status: str = Field(..., description="Suspect status (Absconding, Arrested, etc.)")

    class Config:
        from_attributes = True

class EvidenceOut(BaseModel):
    id: int = Field(..., description="Unique database ID of evidence")
    type: str = Field(..., description="Type of evidence collected")
    description: str = Field(..., description="Description of the evidence")
    collected_at: datetime = Field(..., description="Date and time when the evidence was collected")

    class Config:
        from_attributes = True

class FIRStationInfo(BaseModel):
    id: int = Field(..., description="Police station database ID")
    name: str = Field(..., description="Police station name")
    latitude: float = Field(..., description="Police station latitude coordinate")
    longitude: float = Field(..., description="Police station longitude coordinate")

    class Config:
        from_attributes = True

class FIROfficerInfo(BaseModel):
    id: int = Field(..., description="Officer database ID")
    full_name: str = Field(..., description="Officer full name")
    badge_number: str = Field(..., description="Officer badge number")
    rank: str = Field(..., description="Officer rank")

    class Config:
        from_attributes = True

class FIRDetailOut(BaseModel):
    id: int = Field(..., description="Unique database ID of FIR")
    fir_number: str = Field(..., description="Official FIR registration number")
    title: str = Field(..., description="Brief title of the case")
    description: str = Field(..., description="Detailed description of the incident")
    incident_date: date = Field(..., description="Date of the incident")
    incident_time: time = Field(..., description="Time of the incident")
    latitude: float = Field(..., description="Latitude coordinate of the incident")
    longitude: float = Field(..., description="Longitude coordinate of the incident")
    status: str = Field(..., description="Current status of the case")
    created_at: datetime = Field(..., description="Database insertion timestamp")
    district: DistrictOut = Field(..., description="Assigned police district")
    station: FIRStationInfo = Field(..., description="Assigned police station")
    crime_type: CrimeTypeOut = Field(..., description="Assigned crime category and type")
    officer: Optional[FIROfficerInfo] = Field(None, description="Assigned investigation officer")
    victims: List[VictimOut] = Field(default=[], description="Victims associated with this FIR")
    suspects: List[SuspectOut] = Field(default=[], description="Suspects associated with this FIR")
    evidences: List[EvidenceOut] = Field(default=[], description="Evidence collected for this FIR")

    class Config:
        from_attributes = True
