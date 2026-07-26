from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

class PaginationMeta(BaseModel):
    page: int = Field(..., description="Current page number (1-indexed)")
    page_size: int = Field(..., description="Number of items per page")
    total_items: int = Field(..., description="Total number of items matching filter")
    total_pages: int = Field(..., description="Total number of pages available")

class ErrorDetail(BaseModel):
    code: str = Field(..., description="Machine-readable error classification code")
    message: str = Field(..., description="Human-readable description of the error")
    details: Optional[Dict[str, Any]] = Field(None, description="Detailed field-level context of validation errors or system errors")

class ErrorResponse(BaseModel):
    success: bool = Field(False, description="Always False for error responses")
    error: ErrorDetail
