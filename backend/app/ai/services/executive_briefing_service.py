import logging
from sqlalchemy.orm import Session
from app.services.dashboard import DashboardService
from app.services.district import DistrictService
from app.ai.providers import gemini_provider
from app.ai.prompts.templates import EXECUTIVE_BRIEFING_PROMPT

logger = logging.getLogger("app")

class ExecutiveBriefingService:
    def get_briefing(self, db: Session) -> str:
        """
        Gathers dashboard statistics and feeds them to Gemini to compile the executive briefing.
        """
        try:
            # 1. Gather all required dashboard metrics
            summary = DashboardService.get_summary(db)
            trends = DashboardService.get_trends(db)
            crime_dist = DashboardService.get_crime_distribution(db)
            districts_raw = DistrictService.get_all_districts_stats(db)
            
            # Format inputs
            total_firs = summary["total_firs"]
            solved_cases = (
                summary["status_counts"].get("Chargesheeted", 0) + 
                summary["status_counts"].get("Closed", 0)
            )
            solve_rate = round((solved_cases / total_firs * 100), 1) if total_firs > 0 else 0.0

            # Format District Stats context
            dist_lines = []
            for d in districts_raw[:8]:  # show top 8 districts to keep prompt size optimized
                dist_lines.append(f"- {d['district_name']}: {d['total_firs']} cases, Solve Rate: {d['solve_rate']}%")
            districts_context = "\n".join(dist_lines)

            # Format Crime Type context
            crime_lines = []
            for c in crime_dist["by_category"]:
                crime_lines.append(f"- Category {c['category']}: {c['count']} cases ({c['percentage']}%)")
            for t in crime_dist["top_crime_types"][:5]:
                crime_lines.append(f"- Top Specific {t['name']} ({t['category']}): {t['count']} cases")
            crime_context = "\n".join(crime_lines)

            # Format Monthly Trends context
            trend_lines = []
            for t in trends[-12:]:  # last 12 months
                trend_lines.append(f"- {t['month']}: {t['count']} cases")
            trends_context = "\n".join(trend_lines)

            # 2. Build template prompt
            prompt = EXECUTIVE_BRIEFING_PROMPT.format(
                total_firs=total_firs,
                solve_rate=solve_rate,
                solved_cases=solved_cases,
                total_stations=summary["total_police_stations"],
                total_officers=summary["total_officers"],
                district_stats=districts_context,
                crime_type_stats=crime_context,
                monthly_trends=trends_context
            )

            # 3. Call LLM
            briefing = gemini_provider.generate(
                prompt=prompt,
                system_instruction="You are a senior police operations advisor compiling strategic briefings."
            )
            return briefing

        except Exception as e:
            logger.error(f"Error compiling executive briefing: {e}")
            raise RuntimeError(f"Executive Briefing Compiler Error: {str(e)}")

executive_briefing_service = ExecutiveBriefingService()
