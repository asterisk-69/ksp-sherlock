import logging
from sqlalchemy.orm import Session
from app.services.fir import FIRService
from app.ai.providers import gemini_provider
from app.ai.prompts.templates import CASE_SUMMARIZATION_PROMPT

logger = logging.getLogger("app")

class SummarizationService:
    def get_summary(self, db: Session, fir_id: int) -> str:
        """
        Retrieves FIR details and formats them for the Gemini model to summarize.
        """
        try:
            # 1. Load FIR case detail from database
            fir = FIRService.get_fir_detail(db, fir_id=fir_id)

            # 2. Extract and format child properties
            victims_list = []
            for v in fir.victims:
                age_str = f"Age: {v.age}" if v.age is not None else "Age: N/A"
                victims_list.append(f"{v.name} ({v.gender}, {age_str})")
            victims_context = ", ".join(victims_list) if victims_list else "None registered"

            suspects_list = []
            for s in fir.suspects:
                age_str = f"Age: {s.age}" if s.age is not None else "Age: N/A"
                suspects_list.append(f"{s.name} ({s.gender}, {age_str}, Status: {s.status})")
            suspects_context = ", ".join(suspects_list) if suspects_list else "None registered"

            evidence_list = []
            for e in fir.evidences:
                evidence_list.append(f"- [{e.type}] {e.description} (Collected at: {e.collected_at})")
            evidence_context = "\n".join(evidence_list) if evidence_list else "No evidence logged"

            officer_context = (
                f"{fir.officer.full_name} ({fir.officer.rank}, Badge: {fir.officer.badge_number})"
                if fir.officer else "No officer assigned"
            )

            # 3. Build prompt
            prompt = CASE_SUMMARIZATION_PROMPT.format(
                fir_number=fir.fir_number,
                title=fir.title,
                incident_date=fir.incident_date,
                incident_time=fir.incident_time,
                station_name=fir.station.name,
                district_name=fir.district.name,
                status=fir.status,
                crime_type_category=fir.crime_type.category,
                crime_type_name=fir.crime_type.name,
                description=fir.description,
                victims=victims_context,
                suspects=suspects_context,
                evidence=evidence_context
            )

            # 4. Generate structured summary using Gemini
            summary = gemini_provider.generate(
                prompt=prompt,
                system_instruction="You are a meticulous police sergeant compiling summary files."
            )
            return summary

        except Exception as e:
            logger.error(f"Error compiling case summary for FIR {fir_id}: {e}")
            raise RuntimeError(f"Case Summarizer Error: {str(e)}")

summarization_service = SummarizationService()
