from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.schemas.fir import FIRMinOut

class BriefingRequest(BaseModel):
    options: Optional[Dict[str, Any]] = Field(default=None, description="Optional briefing filters")

class FIRIdRequest(BaseModel):
    fir_id: int = Field(..., description="The database ID of the FIR record")

class NLSearchRequest(BaseModel):
    query: str = Field(..., description="Natural language search query")

class BriefingResponse(BaseModel):
    success: bool
    briefing: str

class CaseSummaryResponse(BaseModel):
    success: bool
    summary: str

class NLSearchResponse(BaseModel):
    success: bool
    filters: Dict[str, Any]
    results: List[FIRMinOut]

class SimilarCaseDetail(BaseModel):
    fir: FIRMinOut
    similarity_score: float
    connection_strength: Optional[int] = Field(default=0, description="Deterministic connection score 0-100")
    shared_attributes: Optional[List[str]] = Field(default=[], description="Shared attribute list")
    reasons: Optional[List[str]] = Field(default=[], description="Reasons for relationship")


class SimilarCasesResponse(BaseModel):
    success: bool
    explanation: str
    cases: List[SimilarCaseDetail]

class InvestigationInsightsResponse(BaseModel):
    success: bool
    insights: str

class SystemInsightsResponse(BaseModel):
    success: bool
    insights: str

class ModusOperandiSchemaResponse(BaseModel):
    success: bool
    mo_analysis: Any

