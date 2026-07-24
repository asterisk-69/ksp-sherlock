import re
import json
import logging
from datetime import date, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models.district import District
from app.models.crime_type import CrimeType
from app.ai.providers import gemini_provider

logger = logging.getLogger("app")

class QueryParserService:
    def parse_query(self, db: Session, query: str) -> Dict[str, Any]:
        """
        Main query parsing entry point. Attempts deterministic parsing first,
        falling back to Gemini LLM parsing if deterministic confidence is low or complex.
        """
        if not query:
            return {}

        # Clean query
        clean_query = query.strip()
        
        # 1. Fetch live mapping lists from DB
        districts = db.query(District).all()
        crime_types = db.query(CrimeType).all()

        # 2. Attempt deterministic parsing
        filters = self._parse_deterministically(clean_query, districts, crime_types)
        
        # Determine if deterministic parse is complete and confident.
        # If we successfully parsed a district, status, or crime type and there are no complex relative time queries,
        # we can bypass the LLM entirely.
        is_complex = any(k in clean_query.lower() for k in ["last year", "ago", "between", "before", "after", "since", "registered during"])
        
        # If filters were matched and it is not a complex query, return the deterministic result
        if filters and not is_complex:
            logger.info(f"Deterministic parser successfully parsed query: {filters}")
            return filters

        # 3. Fallback to Gemini LLM parsing
        logger.info(f"Deterministic parser incomplete. Falling back to Gemini LLM parsing for: '{query}'")
        return self._parse_with_gemini(clean_query, districts, crime_types)

    def _parse_deterministically(self, query: str, districts: List[District], crime_types: List[CrimeType]) -> Dict[str, Any]:
        """
        Performs keyword matching for districts, crime types, statuses, and standard time intervals.
        """
        filters = {}
        lower_query = query.lower()

        # Match case status
        statuses = ["Under Investigation", "Chargesheeted", "Closed", "Untraced"]
        for s in statuses:
            if s.lower() in lower_query:
                filters["status"] = s
                break

        # Match districts (case-insensitive)
        for d in districts:
            if d.name.lower() in lower_query:
                filters["district_id"] = d.id
                break

        # Match crime types (case-insensitive checks on name or category)
        for ct in crime_types:
            if ct.name.lower() in lower_query or ct.category.lower() in lower_query:
                filters["crime_type_id"] = ct.id
                break

        # Match basic temporal keywords (relative to today 2026-07-24)
        today = date(2026, 7, 24)
        if "last month" in lower_query:
            # Previous month is June 2026
            filters["start_date"] = "2026-06-01"
            filters["end_date"] = "2026-06-30"
        elif "this month" in lower_query:
            filters["start_date"] = "2026-07-01"
            filters["end_date"] = "2026-07-31"
        elif "last 30 days" in lower_query:
            start = today - timedelta(days=30)
            filters["start_date"] = start.strftime("%Y-%m-%d")
            filters["end_date"] = today.strftime("%Y-%m-%d")
        elif "this year" in lower_query:
            filters["start_date"] = "2026-01-01"
            filters["end_date"] = "2026-12-31"

        # Attempt to extract search keywords if no specific filters matched
        if not filters:
            # Simple fallback search keyword extraction for brief queries
            words = [w for w in query.split() if len(w) > 3]
            if len(words) <= 3:
                filters["search"] = " ".join(words)

        return filters

    def _parse_with_gemini(self, query: str, districts: List[District], crime_types: List[CrimeType]) -> Dict[str, Any]:
        """
        Use Gemini 2.5 Flash fallback to convert query to filters parameters.
        """
        # Format mapping contexts for prompt injection
        districts_ctx = "\n".join([f"- {d.name} (ID: {d.id})" for d in districts])
        crimes_ctx = "\n".join([f"- {c.category} - {c.name} (ID: {c.id})" for c in crime_types])
        today_str = "2026-07-24"

        system_instruction = (
            "You are a telemetry filter mapper. Your goal is to map user natural language questions "
            "into structured JSON filter parameters matching database mappings."
        )

        prompt = (
            "Given the user request, convert it to a valid JSON filter dictionary using the lookup catalogs.\n\n"
            f"CURRENT DATE: {today_str}\n\n"
            f"AVAILABLE DISTRICTS IN SECTORS:\n{districts_ctx}\n\n"
            f"AVAILABLE CRIME CLASSIFICATIONS:\n{crimes_ctx}\n\n"
            "USER REQUEST:\n"
            f"\"{query}\"\n\n"
            "TARGET JSON SCHEMA:\n"
            "{\n"
            "  \"district_id\": int or null,\n"
            "  \"crime_type_id\": int or null,\n"
            "  \"status\": string or null (must match exactly: \"Under Investigation\", \"Chargesheeted\", \"Closed\", \"Untraced\"),\n"
            "  \"start_date\": \"YYYY-MM-DD\" string or null,\n"
            "  \"end_date\": \"YYYY-MM-DD\" string or null,\n"
            "  \"search\": string or null (extracted keyword search phrase, e.g. \"murder weapon\")\n"
            "}\n\n"
            "Guidelines:\n"
            "- Only map to a district_id or crime_type_id if there is a clear match in the description text.\n"
            "- Extract date filters relative to CURRENT DATE. For example, 'last week' or '2 weeks ago' must map to YYYY-MM-DD bounds.\n"
            "- Never generate raw SQL. Do not generate SQL strings under any circumstances.\n"
            "- Return ONLY valid, minified raw JSON. No markdown tags, no markdown code blocks, no chat formatting."
        )

        try:
            raw_response = gemini_provider.generate(prompt=prompt, system_instruction=system_instruction)
            
            # Clean response from markdown wraps if LLM output includes them
            cleaned = raw_response.strip()
            if cleaned.startswith("```"):
                # strip out markdown blocks
                cleaned = re.sub(r"^```(json)?", "", cleaned)
                cleaned = re.sub(r"```$", "", cleaned)
                cleaned = cleaned.strip()

            result = json.loads(cleaned)
            logger.info(f"Gemini fallback successfully parsed query to filters: {result}")
            return result
        except Exception as e:
            logger.error(f"Gemini query parser fallback failed: {e}. Returning empty filters.")
            # Graceful recovery: return empty filters so query is returned without crashing
            return {}

query_parser_service = QueryParserService()
