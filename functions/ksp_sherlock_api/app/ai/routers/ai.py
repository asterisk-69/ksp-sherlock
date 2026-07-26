import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.fir import FIRService
from app.schemas.fir import FIRMinOut
from app.ai.schemas import (
    BriefingRequest,
    FIRIdRequest,
    NLSearchRequest,
    BriefingResponse,
    CaseSummaryResponse,
    SimilarCaseDetail,
    SimilarCasesResponse,
    InvestigationInsightsResponse,
    SystemInsightsResponse,
    NLSearchResponse,
    ModusOperandiSchemaResponse
)
from app.ai.services.executive_briefing_service import executive_briefing_service
from app.ai.services.summarization_service import summarization_service
from app.ai.services.investigation_service import investigation_service
from app.ai.services.rag_service import rag_service
from app.ai.services.query_parser import query_parser_service
from app.ai.services.mo_detection_service import modus_operandi_service

logger = logging.getLogger("app")

router = APIRouter(prefix="/ai", tags=["AI Copilot"])

@router.post("/executive-briefing", response_model=BriefingResponse)
def get_executive_briefing(request: BriefingRequest, db: Session = Depends(get_db)):
    """
    Generate an executive summary briefing for police leadership based on dashboard telemetry.
    """
    try:
        briefing = executive_briefing_service.get_briefing(db)
        return BriefingResponse(success=True, briefing=briefing)
    except Exception as e:
        logger.error(f"Error in /executive-briefing: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to compile operational executive briefing: {str(e)}"
        )

@router.post("/summarize-fir", response_model=CaseSummaryResponse)
def summarize_fir_case(request: FIRIdRequest, db: Session = Depends(get_db)):
    """
    Generate a structured incident overview, victim/suspect dossier, and next steps for an FIR.
    """
    try:
        summary = summarization_service.get_summary(db, fir_id=request.fir_id)
        return CaseSummaryResponse(success=True, summary=summary)
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in /summarize-fir: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate FIR summarization: {str(e)}"
        )

@router.post("/modus-operandi", response_model=ModusOperandiSchemaResponse)
def get_modus_operandi(request: FIRIdRequest, db: Session = Depends(get_db)):
    """
    Generate a structured Modus Operandi report for an FIR using Gemini AI analysis of similar cases.
    """
    try:
        mo = modus_operandi_service.get_modus_operandi(db, fir_id=request.fir_id)
        return ModusOperandiSchemaResponse(success=True, mo_analysis=mo)
    except Exception as e:
        logger.error(f"Error in /modus-operandi: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Modus Operandi detection report: {str(e)}"
        )

@router.post("/similar-cases", response_model=SimilarCasesResponse)
def find_similar_cases(request: FIRIdRequest, db: Session = Depends(get_db)):
    """
    Retrieve top similar cases using semantic vector search and explain their MoD connections.
    """
    try:
        # Load details
        target_fir = FIRService.get_fir_detail(db, fir_id=request.fir_id)
        
        # Query FAISS index for top matches
        matches = rag_service.find_similar_firs(db, fir_id=request.fir_id, top_k=5)
        
        # Explain links using LLM
        matched_firs = [m[0] for m in matches]
        explanation = rag_service.explain_similarity(target_fir, matched_firs)

        # Format case details response
        cases_detail = []
        for fir, score in matches:
            fir_min = FIRMinOut(
                id=fir.id,
                fir_number=fir.fir_number,
                title=fir.title,
                incident_date=fir.incident_date,
                incident_time=fir.incident_time,
                status=fir.status,
                district_name=fir.district.name if fir.district else "",
                station_name=fir.station.name if fir.station else "",
                crime_type_name=fir.crime_type.name if fir.crime_type else "",
                officer_name=fir.officer.full_name if fir.officer else None
            )

            # Deterministic connection strength scoring
            strength_score = 0
            reasons = []
            shared_attributes = []

            # Check same suspects
            target_sus_ids = {s.id for s in target_fir.suspects} if hasattr(target_fir, 'suspects') and target_fir.suspects else set()
            match_sus_ids = {s.id for s in fir.suspects} if fir.suspects else set()
            common_sus_ids = target_sus_ids.intersection(match_sus_ids)
            if common_sus_ids:
                strength_score += 35 * len(common_sus_ids)
                shared_attributes.append("Same Suspect")
                common_names = [s.name for s in fir.suspects if s.id in common_sus_ids]
                reasons.append(f"Same Suspect: {', '.join(common_names)} is named in both cases.")

            # Check same officer
            if target_fir.officer_id and target_fir.officer_id == fir.officer_id:
                strength_score += 15
                shared_attributes.append("Same Officer")
                officer_name = target_fir.officer.full_name if target_fir.officer else "Same Officer"
                reasons.append(f"Same Officer: Handled by the same investigating officer ({officer_name}).")

            # Check same district
            if target_fir.district_id == fir.district_id:
                strength_score += 10
                shared_attributes.append("Same District")
                district_name = target_fir.district.name if target_fir.district else "Same District"
                reasons.append(f"Same District: Both incidents occurred in the {district_name} district.")

            # Check same police station
            if target_fir.station_id == fir.station_id:
                strength_score += 15
                shared_attributes.append("Same Police Station")
                station_name = target_fir.station.name if target_fir.station else "Same Police Station"
                reasons.append(f"Same Police Station: Both cases registered at the {station_name} station.")

            # Check same crime type
            if target_fir.crime_type_id == fir.crime_type_id:
                strength_score += 15
                shared_attributes.append("Same Crime Type")
                crime_name = target_fir.crime_type.name if target_fir.crime_type else "Same Crime Type"
                reasons.append(f"Same Crime Category: Both classified as {crime_name}.")

            # Check semantic similarity (score is L2 distance, lower is better. We add points if distance < 1.2)
            if score < 1.2:
                strength_score += 10
                shared_attributes.append("Similar Modus Operandi")
                reasons.append("Similar Modus Operandi: Strong semantic similarity in case description.")

            # Add a base similarity connection point
            if not shared_attributes:
                reasons.append("Semantic Link: Cases have similar contextual elements.")

            connection_strength = min(strength_score, 100)
            if connection_strength == 0:
                connection_strength = max(10, int((2.0 - score) * 20)) # base score based on L2 distance

            cases_detail.append(
                SimilarCaseDetail(
                    fir=fir_min,
                    similarity_score=score,
                    connection_strength=connection_strength,
                    shared_attributes=shared_attributes,
                    reasons=reasons
                )
            )


        return SimilarCasesResponse(
            success=True,
            explanation=explanation,
            cases=cases_detail
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in /similar-cases: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to compile semantic similarity matching: {str(e)}"
        )

@router.post("/investigation-insights", response_model=InvestigationInsightsResponse)
def get_investigation_insights(request: FIRIdRequest, db: Session = Depends(get_db)):
    """
    Generate tactical advisory recommendations, motives, and physical/digital evidence capture directives.
    """
    try:
        insights = investigation_service.get_case_insights(db, fir_id=request.fir_id)
        return InvestigationInsightsResponse(success=True, insights=insights)
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in /investigation-insights: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to compile case investigation insights: {str(e)}"
        )

@router.post("/system-insights", response_model=SystemInsightsResponse)
def get_system_insights(request: BriefingRequest, db: Session = Depends(get_db)):
    """
    Compile statewide crime threat pattern analyses and strategic resource alignments.
    """
    try:
        insights = investigation_service.get_system_insights(db)
        return SystemInsightsResponse(success=True, insights=insights)
    except Exception as e:
        logger.error(f"Error in /system-insights: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to compile strategic intelligence insights: {str(e)}"
        )

@router.post("/nl-search", response_model=NLSearchResponse)
def natural_language_search(request: NLSearchRequest, db: Session = Depends(get_db)):
    """
    Convert a natural language search query into structural filters and retrieve matching FIRs.
    """
    try:
        # Parse NL query
        filters = query_parser_service.parse_query(db, request.query)

        # Extract dates
        start_date_str = filters.get("start_date")
        end_date_str = filters.get("end_date")
        
        start_date = None
        if start_date_str:
            try:
                start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            except ValueError:
                pass
                
        end_date = None
        if end_date_str:
            try:
                end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            except ValueError:
                pass

        # Query using the existing FIR Service (keeps all DB operations local and safe)
        fir_response = FIRService.get_firs(
            db=db,
            page=1,
            page_size=50,  # return top 50 matches for NL Search
            district_id=filters.get("district_id"),
            crime_type_id=filters.get("crime_type_id"),
            status_filter=filters.get("status"),
            start_date=start_date,
            end_date=end_date,
            search=filters.get("search")
        )

        results = [FIRMinOut(**item) for item in fir_response["items"]]

        return NLSearchResponse(
            success=True,
            filters=filters,
            results=results
        )
    except Exception as e:
        logger.error(f"Error in /nl-search: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process natural language search parsing: {str(e)}"
        )
