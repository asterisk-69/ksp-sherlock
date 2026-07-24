import logging
from sqlalchemy.orm import Session
from app.services.fir import FIRService
from app.services.dashboard import DashboardService
from app.ai.providers import gemini_provider
from app.ai.prompts.templates import INVESTIGATION_INSIGHTS_PROMPT, SYSTEM_INSIGHTS_PROMPT

logger = logging.getLogger("app")

class InvestigationService:
    def get_case_insights(self, db: Session, fir_id: int) -> str:
        """
        Gathers details of a single case and uses Gemini to generate investigation insights.
        """
        try:
            fir = FIRService.get_fir_detail(db, fir_id=fir_id)

            # Format child lists
            victims_list = [f"{v.name} ({v.gender}, Age: {v.age})" for v in fir.victims]
            victims_context = ", ".join(victims_list) if victims_list else "None registered"

            suspects_list = [f"{s.name} ({s.gender}, Age: {s.age}, Status: {s.status})" for s in fir.suspects]
            suspects_context = ", ".join(suspects_list) if suspects_list else "None registered"

            evidence_list = [f"- [{e.type}] {e.description}" for e in fir.evidences]
            evidence_context = "\n".join(evidence_list) if evidence_list else "No evidence logged"

            prompt = INVESTIGATION_INSIGHTS_PROMPT.format(
                fir_number=fir.fir_number,
                crime_type_category=fir.crime_type.category,
                crime_type_name=fir.crime_type.name,
                title=fir.title,
                description=fir.description,
                victims=victims_context,
                suspects=suspects_context,
                evidence=evidence_context,
                station_name=fir.station.name,
                district_name=fir.district.name
            )

            insights = gemini_provider.generate(
                prompt=prompt,
                system_instruction="You are a senior investigation detective inspector providing analytical leads."
            )
            return insights

        except Exception as e:
            logger.error(f"Error compiling case insights for FIR {fir_id}: {e}")
            raise RuntimeError(f"Case Insights Compiler Error: {str(e)}")

    def get_system_insights(self, db: Session) -> str:
        """
        Gathers overall system metrics and compiles high-level crime pattern insights.
        """
        try:
            summary = DashboardService.get_summary(db)
            crime_dist = DashboardService.get_crime_distribution(db)

            # Format summary context
            metrics = (
                f"- Total cases registered: {summary['total_firs']}\n"
                f"- Active force size: {summary['total_officers']} officers\n"
                f"- Active police stations: {summary['total_police_stations']}\n"
                f"- Evidence catalog size: {summary['total_evidence']} pieces\n"
                f"- Suspects absconding: {summary['suspect_status_counts'].get('Absconding', 0)}\n"
                f"- Suspects arrested: {summary['suspect_status_counts'].get('Arrested', 0)}\n"
            )

            # Format category breakdown context
            cat_lines = []
            for c in crime_dist["by_category"]:
                cat_lines.append(f"- Category {c['category']}: {c['count']} cases ({c['percentage']}%)")
            metrics += "\nCRIME CATEGORIES BREAKDOWN:\n" + "\n".join(cat_lines)

            prompt = SYSTEM_INSIGHTS_PROMPT.format(system_metrics=metrics)

            insights = gemini_provider.generate(
                prompt=prompt,
                system_instruction="You are a strategic crime pattern analyst advising the DGP office."
            )
            return insights

        except Exception as e:
            logger.error(f"Error compiling system insights: {e}")
            raise RuntimeError(f"System Insights Compiler Error: {str(e)}")

investigation_service = InvestigationService()
