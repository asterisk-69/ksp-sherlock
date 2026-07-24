from typing import Any, Dict, List
from pydantic import BaseModel, Field
from datetime import date

class DashboardSummaryResponse(BaseModel):
    total_firs: int = Field(..., description="Total number of FIRs registered")
    status_counts: Dict[str, int] = Field(..., description="Counts of FIRs grouped by status")
    total_districts: int = Field(..., description="Total number of police districts")
    total_police_stations: int = Field(..., description="Total number of police stations")
    total_officers: int = Field(..., description="Total number of police officers")
    total_suspects: int = Field(..., description="Total number of unique suspects across cases")
    suspect_status_counts: Dict[str, int] = Field(..., description="Counts of suspects grouped by their status")
    total_victims: int = Field(..., description="Total number of unique victims across cases")
    total_evidence: int = Field(..., description="Total number of evidence records collected")

class DashboardTrendItem(BaseModel):
    month: str = Field(..., description="Aggregated year-month string (YYYY-MM)")
    count: int = Field(..., description="FIR count for this month")

class DashboardCrimeDistributionItem(BaseModel):
    category: str = Field(..., description="Crime category name")
    count: int = Field(..., description="Number of cases in this category")
    percentage: float = Field(..., description="Percentage of total cases")

class TopCrimeTypeItem(BaseModel):
    name: str = Field(..., description="Crime type name")
    category: str = Field(..., description="Crime category name")
    count: int = Field(..., description="Number of cases")

class DashboardCrimeDistribution(BaseModel):
    by_category: List[DashboardCrimeDistributionItem] = Field(..., description="Breakdown of crimes by categories")
    top_crime_types: List[TopCrimeTypeItem] = Field(..., description="Top 10 most common specific crime types")

class DashboardRecentFIR(BaseModel):
    id: int = Field(..., description="Unique database ID of FIR")
    fir_number: str = Field(..., description="Official FIR registration number")
    title: str = Field(..., description="Brief title of the case")
    incident_date: date = Field(..., description="Date of the incident")
    status: str = Field(..., description="Current status of the case")
    district: str = Field(..., description="Name of the district")
    station: str = Field(..., description="Name of the police station")
    crime_type: str = Field(..., description="Name of the crime type")

class DashboardDistrictHeatmapItem(BaseModel):
    district: str = Field(..., description="Name of the district")
    crime_count: int = Field(..., description="Total crime count (FIR count) in this district")

