from app.schemas.common import PaginationMeta, ErrorDetail, ErrorResponse
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    DashboardTrendItem,
    DashboardCrimeDistributionItem,
    DashboardCrimeDistribution,
    DashboardRecentFIR,
    DashboardDistrictHeatmapItem
)
from app.schemas.district import DistrictOut, DistrictStats
from app.schemas.crime_type import CrimeTypeOut, CrimeTypeStats
from app.schemas.officer import OfficerOut, OfficerCaseStats, OfficerDetailOut, OfficerListResponse
from app.schemas.fir import FIRMinOut, FIRListResponse, FIRDetailOut, VictimOut, SuspectOut, EvidenceOut

__all__ = [
    "PaginationMeta",
    "ErrorDetail",
    "ErrorResponse",
    "DashboardSummaryResponse",
    "DashboardTrendItem",
    "DashboardCrimeDistributionItem",
    "DashboardCrimeDistribution",
    "DashboardRecentFIR",
    "DashboardDistrictHeatmapItem",
    "DistrictOut",
    "DistrictStats",
    "CrimeTypeOut",
    "CrimeTypeStats",
    "OfficerOut",
    "OfficerCaseStats",
    "OfficerDetailOut",
    "OfficerListResponse",
    "FIRMinOut",
    "FIRListResponse",
    "FIRDetailOut",
    "VictimOut",
    "SuspectOut",
    "EvidenceOut"
]
