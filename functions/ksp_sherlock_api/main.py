import os
import json
import logging
from datetime import datetime
import sys
# Eject typing_extensions from import cache to force reload from local function path
if 'typing_extensions' in sys.modules:
    del sys.modules['typing_extensions']

# Import typing_extensions and apply monkeypatch for PEP 728 keyword argument 'extra_items' compatibility
import typing_extensions
orig_typeddict_meta_new = typing_extensions._TypedDictMeta.__new__
def patched_typeddict_meta_new(cls, name, bases, ns, *, total=True, closed=False, **kwargs):
    kwargs.pop('extra_items', None)
    return orig_typeddict_meta_new(cls, name, bases, ns, total=total, closed=closed, **kwargs)
typing_extensions._TypedDictMeta.__new__ = patched_typeddict_meta_new

from flask import Flask, Request, request, make_response, jsonify, g
from flask_cors import CORS
import zcatalyst_sdk

from sqlalchemy.orm import Session
from app.database.session import SessionLocal

# Import existing Services
from app.services import (
    DashboardService,
    DistrictService,
    CrimeTypeService,
    OfficerService,
)
from app.services.network_analysis import NetworkAnalysisService
from app.services.trend_analysis import TrendAnalysisService
from app.services.suspect import SuspectService
from app.services.fir import FIRService



# Import Schemas
from app.schemas import (
    DistrictOut,
    DistrictStats,
    CrimeTypeOut,
    OfficerOut,
)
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

# Initialize Flask dispatcher app
app = Flask(__name__)
CORS(app)

logger = logging.getLogger("app")

# Database session management in Flask request lifecycle
def get_db() -> Session:
    if "db" not in g:
        g.db = SessionLocal()
    return g.db

@app.teardown_appcontext
def teardown_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

# Serialization helper
def serialize_item(x):
    from pydantic import BaseModel
    import sqlalchemy
    import datetime
    from decimal import Decimal
    from collections.abc import Mapping

    if isinstance(x, BaseModel):
        return serialize_item(x.model_dump())
        
    if isinstance(x, (datetime.time, datetime.date, datetime.datetime)):
        return x.isoformat()
        
    if isinstance(x, Decimal):
        return float(x)
        
    if hasattr(x, "_mapping"):
        try:
            return serialize_item(dict(x._mapping))
        except Exception:
            pass
            
    if isinstance(x, Mapping) and not isinstance(x, dict):
        try:
            return serialize_item(dict(x))
        except Exception:
            pass

    try:
        state = sqlalchemy.inspect(x)
        if state is not None:
            columns = state.mapper.column_attrs.keys()
            return {col: serialize_item(getattr(x, col)) for col in columns}
    except Exception:
        pass

    if isinstance(x, list):
        return [serialize_item(item) for item in x]
    if isinstance(x, dict):
        return {k: serialize_item(v) for k, v in x.items()}
    return x

def json_response(data, status_code=200):
    return make_response(jsonify(serialize_item(data)), status_code)

# Custom error handlers
@app.errorhandler(404)
def resource_not_found(e):
    return make_response(jsonify({
        "success": False,
        "error": {
            "code": "NOT_FOUND",
            "message": "The requested resource could not be found."
        }
    }), 404)

@app.errorhandler(500)
def internal_server_error(e):
    logger.exception("Internal Server Error")
    return make_response(jsonify({
        "success": False,
        "error": {
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred on the server."
        }
    }), 500)

# Routes Definitions

@app.route("/health", methods=["GET"])
@app.route("/api/v1/health", methods=["GET"])
def health_check():
    from app.core.config import settings
    return jsonify({
        "status": "healthy",
        "app_name": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
        "debug_mode": settings.DEBUG,
    })

# 1. Dashboard Routes
@app.route("/api/v1/dashboard/summary", methods=["GET"])
def read_dashboard_summary():
    return json_response(DashboardService.get_summary(get_db()))

@app.route("/api/v1/dashboard/trends", methods=["GET"])
def read_dashboard_trends():
    return json_response(DashboardService.get_trends(get_db()))

@app.route("/api/v1/dashboard/crime-distribution", methods=["GET"])
def read_crime_distribution():
    return json_response(DashboardService.get_crime_distribution(get_db()))

@app.route("/api/v1/dashboard/recent-firs", methods=["GET"])
def read_recent_firs():
    return json_response(DashboardService.get_recent_firs(get_db()))

@app.route("/api/v1/dashboard/district-heatmap", methods=["GET"])
def read_district_heatmap():
    return json_response(DashboardService.get_district_heatmap(get_db()))

@app.route("/api/v1/dashboard/time-heatmap", methods=["GET"])
def read_time_heatmap():
    district_id = request.args.get("district_id", type=int)
    crime_type_id = request.args.get("crime_type_id", type=int)
    station_id = request.args.get("station_id", type=int)
    return json_response(DashboardService.get_time_heatmap(
        get_db(), 
        district_id=district_id, 
        crime_type_id=crime_type_id, 
        station_id=station_id
    ))

# 2. Network Analysis Routes
@app.route("/api/v1/network/graph", methods=["GET"])
def get_network_graph():
    limit = request.args.get("limit", default=100, type=int)
    return json_response(NetworkAnalysisService.get_network_graph(get_db(), limit=limit))

# 3. Anomaly Trend Alerts Routes
@app.route("/api/v1/trends/alerts", methods=["GET"])
def get_trends_alerts():
    return json_response(TrendAnalysisService.get_trends_alerts(get_db()))

# 4. Suspect Profiles Routes
@app.route("/api/v1/suspects", methods=["GET"])
def read_suspects():
    q = request.args.get("q")
    limit = request.args.get("limit", default=50, type=int)
    return json_response(SuspectService.get_suspects_list(get_db(), search=q, limit=limit))

@app.route("/api/v1/suspects/<int:suspect_id>", methods=["GET"])
def read_suspect_detail(suspect_id):
    detail = SuspectService.get_suspect_detail(get_db(), suspect_id=suspect_id)
    if not detail:
        return make_response(jsonify({
            "success": False,
            "error": {"code": "NOT_FOUND", "message": f"Suspect with ID {suspect_id} not found."}
        }), 404)
    return json_response(detail)

# 5. FIR Records Routes
@app.route("/api/v1/firs", methods=["GET"])
def read_firs():
    page = request.args.get("page", default=1, type=int)
    page_size = request.args.get("page_size", default=20, type=int)
    district_id = request.args.get("district_id", type=int)
    station_id = request.args.get("station_id", type=int)
    crime_type_id = request.args.get("crime_type_id", type=int)
    status = request.args.get("status")
    
    start_date_str = request.args.get("start_date")
    start_date = None
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        except ValueError:
            pass
            
    end_date_str = request.args.get("end_date")
    end_date = None
    if end_date_str:
        try:
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        except ValueError:
            pass
            
    search = request.args.get("q")
    sort_by = request.args.get("sort_by", default="incident_date")
    sort_order = request.args.get("sort_order", default="desc")
    
    return json_response(FIRService.get_firs(
        db=get_db(),
        page=page,
        page_size=page_size,
        district_id=district_id,
        station_id=station_id,
        crime_type_id=crime_type_id,
        status_filter=status,
        start_date=start_date,
        end_date=end_date,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order
    ))

@app.route("/api/v1/firs/<int:fir_id>", methods=["GET"])
def read_fir_detail(fir_id):
    fir = FIRService.get_fir_detail(get_db(), fir_id=fir_id)
    if not fir:
        return make_response(jsonify({
            "success": False,
            "error": {"code": "NOT_FOUND", "message": f"FIR with ID {fir_id} not found."}
        }), 404)
    # Explicitly build response dict with needed relationships to avoid
    # generic ORM relationship traversal (which causes circular reference cascades)
    detail = serialize_item(fir)
    detail["district"] = serialize_item(fir.district) if fir.district else None
    detail["station"] = serialize_item(fir.station) if fir.station else None
    detail["crime_type"] = serialize_item(fir.crime_type) if fir.crime_type else None
    detail["officer"] = serialize_item(fir.officer) if fir.officer else None
    detail["victims"] = [serialize_item(v) for v in fir.victims] if fir.victims else []
    detail["suspects"] = [serialize_item(s) for s in fir.suspects] if fir.suspects else []
    detail["evidences"] = [serialize_item(e) for e in fir.evidences] if fir.evidences else []
    return make_response(jsonify(detail), 200)

# 6. Districts & Stations Routes
@app.route("/api/v1/districts", methods=["GET"])
def read_districts():
    return json_response(DistrictService.get_all_districts(get_db()))

@app.route("/api/v1/districts/all-stations", methods=["GET"])
def read_all_stations():
    from app.models import PoliceStation
    stations = get_db().query(PoliceStation).order_by(PoliceStation.name.asc()).all()
    return jsonify([{"id": s.id, "name": s.name, "district_id": s.district_id} for s in stations])

@app.route("/api/v1/districts/statistics", methods=["GET"])
def read_all_districts_statistics():
    return json_response(DistrictService.get_all_districts_stats(get_db()))

@app.route("/api/v1/districts/<int:district_id>/statistics", methods=["GET"])
def read_district_statistics(district_id):
    stats = DistrictService.get_district_stats(get_db(), district_id=district_id)
    if not stats:
        return make_response(jsonify({
            "success": False,
            "error": {"code": "NOT_FOUND", "message": f"District with ID {district_id} not found."}
        }), 404)
    return json_response(stats)

@app.route("/api/v1/districts/<int:district_id>/stations", methods=["GET"])
def read_district_stations(district_id):
    from app.models import PoliceStation
    stations = get_db().query(PoliceStation).filter(PoliceStation.district_id == district_id).order_by(PoliceStation.name.asc()).all()
    return jsonify([{"id": s.id, "name": s.name} for s in stations])

# 7. Crime Categories Routes
@app.route("/api/v1/crime-types", methods=["GET"])
def read_crime_types():
    return json_response(CrimeTypeService.get_all_crime_types(get_db()))

@app.route("/api/v1/crime-types/statistics", methods=["GET"])
def read_all_crime_types_statistics():
    return json_response(CrimeTypeService.get_all_crime_types_stats(get_db()))

@app.route("/api/v1/crime-types/<int:crime_id>/statistics", methods=["GET"])
def read_crime_type_statistics(crime_id):
    stats = CrimeTypeService.get_crime_type_stats(get_db(), crime_type_id=crime_id)
    if not stats:
        return make_response(jsonify({
            "success": False,
            "error": {"code": "NOT_FOUND", "message": f"Crime Type with ID {crime_id} not found."}
        }), 404)
    return json_response(stats)

# 8. Officers Routes
@app.route("/api/v1/officers", methods=["GET"])
def read_officers():
    page = request.args.get("page", default=1, type=int)
    page_size = request.args.get("page_size", default=20, type=int)
    station_id = request.args.get("station_id", type=int)
    district_id = request.args.get("district_id", type=int)
    rank = request.args.get("rank")
    search = request.args.get("q")
    
    return json_response(OfficerService.get_officers(
        db=get_db(),
        page=page,
        page_size=page_size,
        station_id=station_id,
        district_id=district_id,
        rank=rank,
        search=search
    ))

@app.route("/api/v1/officers/<int:officer_id>", methods=["GET"])
def read_officer_detail(officer_id):
    detail = OfficerService.get_officer_detail(get_db(), officer_id=officer_id)
    if not detail:
        return make_response(jsonify({
            "success": False,
            "error": {"code": "NOT_FOUND", "message": f"Officer with ID {officer_id} not found."}
        }), 404)
    return json_response(detail)

# 9. AI Copilot Routes
@app.route("/api/v1/ai/executive-briefing", methods=["POST"])
def get_executive_briefing():
    try:
        from app.ai.services.executive_briefing_service import executive_briefing_service
        briefing = executive_briefing_service.get_briefing(get_db())
        return json_response(BriefingResponse(success=True, briefing=briefing))
    except Exception as e:
        logger.error(f"Error in /executive-briefing: {e}")
        return make_response(jsonify({
            "success": False,
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": f"Failed to compile operational executive briefing: {str(e)}"}
        }), 500)

@app.route("/api/v1/ai/summarize-fir", methods=["POST"])
def summarize_fir_case():
    try:
        from app.ai.services.summarization_service import summarization_service
        payload = request.get_json() or {}
        req = FIRIdRequest(**payload)
        summary = summarization_service.get_summary(get_db(), fir_id=req.fir_id)
        return json_response(CaseSummaryResponse(success=True, summary=summary))
    except Exception as e:
        logger.error(f"Error in /summarize-fir: {e}")
        return make_response(jsonify({
            "success": False,
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": f"Failed to generate FIR summarization: {str(e)}"}
        }), 500)

@app.route("/api/v1/ai/modus-operandi", methods=["POST"])
def get_modus_operandi():
    try:
        from app.ai.services.mo_detection_service import modus_operandi_service
        payload = request.get_json() or {}
        req = FIRIdRequest(**payload)
        mo = modus_operandi_service.get_modus_operandi(get_db(), fir_id=req.fir_id)
        return json_response(ModusOperandiSchemaResponse(success=True, mo_analysis=mo))
    except Exception as e:
        logger.error(f"Error in /modus-operandi: {e}")
        return make_response(jsonify({
            "success": False,
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": f"Failed to generate Modus Operandi detection report: {str(e)}"}
        }), 500)

@app.route("/api/v1/ai/similar-cases", methods=["POST"])
def find_similar_cases():
    try:
        from app.ai.services.rag_service import rag_service
        payload = request.get_json() or {}
        req = FIRIdRequest(**payload)
        db = get_db()
        target_fir = FIRService.get_fir_detail(db, fir_id=req.fir_id)
        matches = rag_service.find_similar_firs(db, fir_id=req.fir_id, top_k=5)
        matched_firs = [m[0] for m in matches]
        explanation = rag_service.explain_similarity(target_fir, matched_firs)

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
            target_sus_ids = {s.id for s in target_fir.suspects} if hasattr(target_fir, "suspects") and target_fir.suspects else set()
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
                connection_strength = max(10, int((2.0 - score) * 20))

            cases_detail.append(
                SimilarCaseDetail(
                    fir=fir_min,
                    similarity_score=score,
                    connection_strength=connection_strength,
                    shared_attributes=shared_attributes,
                    reasons=reasons
                )
            )

        return json_response(SimilarCasesResponse(
            success=True,
            explanation=explanation,
            cases=cases_detail
        ))
    except Exception as e:
        logger.error(f"Error in /similar-cases: {e}")
        return make_response(jsonify({
            "success": False,
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": f"Failed to compile semantic similarity matching: {str(e)}"}
        }), 500)

@app.route("/api/v1/ai/investigation-insights", methods=["POST"])
def get_investigation_insights():
    try:
        from app.ai.services.investigation_service import investigation_service
        payload = request.get_json() or {}
        req = FIRIdRequest(**payload)
        insights = investigation_service.get_case_insights(get_db(), fir_id=req.fir_id)
        return json_response(InvestigationInsightsResponse(success=True, insights=insights))
    except Exception as e:
        logger.error(f"Error in /investigation-insights: {e}")
        return make_response(jsonify({
            "success": False,
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": f"Failed to compile case investigation insights: {str(e)}"}
        }), 500)

@app.route("/api/v1/ai/system-insights", methods=["POST"])
def get_system_insights():
    try:
        from app.ai.services.investigation_service import investigation_service
        insights = investigation_service.get_system_insights(get_db())
        return json_response(SystemInsightsResponse(success=True, insights=insights))
    except Exception as e:
        logger.error(f"Error in /system-insights: {e}")
        return make_response(jsonify({
            "success": False,
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": f"Failed to compile strategic intelligence insights: {str(e)}"}
        }), 500)

@app.route("/api/v1/ai/nl-search", methods=["POST"])
def natural_language_search():
    try:
        from app.ai.services.query_parser import query_parser_service
        payload = request.get_json() or {}
        req = NLSearchRequest(**payload)
        db = get_db()
        filters = query_parser_service.parse_query(db, req.query)
        
        start_date_str = filters.get("start_date")
        start_date = None
        if start_date_str:
            try:
                start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            except ValueError:
                pass
                
        end_date_str = filters.get("end_date")
        end_date = None
        if end_date_str:
            try:
                end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            except ValueError:
                pass

        fir_response = FIRService.get_firs(
            db=db,
            page=1,
            page_size=50,
            district_id=filters.get("district_id"),
            crime_type_id=filters.get("crime_type_id"),
            status_filter=filters.get("status"),
            start_date=start_date,
            end_date=end_date,
            search=filters.get("search")
        )
        results = [FIRMinOut(**item) for item in fir_response["items"]]
        return json_response(NLSearchResponse(success=True, filters=filters, results=results))
    except Exception as e:
        logger.error(f"Error in /nl-search: {e}")
        return make_response(jsonify({
            "success": False,
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": f"Failed to process natural language search parsing: {str(e)}"}
        }), 500)

# Mandatory handler entrypoint invoked by Zoho Catalyst Advanced I/O
def handler(request: Request):
    try:
        # Initialize the Catalyst SDK context
        zcatalyst_sdk.initialize()
        
        # Dispatch parsed Flask Request context to app's routes
        with app.request_context(request.environ):
            response = app.full_dispatch_request()
            return response
    except Exception as e:
        logger.error(f"Unhandled error in Catalyst Advanced I/O handler: {e}", exc_info=True)
        return make_response(jsonify({
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": f"Unhandled error: {str(e)}"
            }
        }), 500)
