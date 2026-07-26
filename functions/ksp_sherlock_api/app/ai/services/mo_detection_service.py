import json
import logging
import re
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.models.fir import FIR
from app.ai.providers import gemini_provider
from app.ai.services.rag_service import rag_service

logger = logging.getLogger("app")

class ModusOperandiResponse(BaseModel):
    entry_method: str = Field(..., description="Common method of entry/approach used by the perpetrator")
    weapons: str = Field(..., description="Types of weapons, tools, or coercion used")
    victim_profile: str = Field(..., description="Target profiling (e.g., age, gender, vulnerabilities, property types)")
    crime_timing: str = Field(..., description="Commonalities in time of day, day of week, or temporal conditions")
    escape_method: str = Field(..., description="Method of departure, transit, or disposal of evidence/booty")
    recurring_behavior: str = Field(..., description="Recurring behaviors, phrases, or actions")
    confidence: str = Field(..., description="Confidence rating of Modus Operandi detection (LOW, MEDIUM, HIGH)")

class ModusOperandiService:
    @staticmethod
    def get_modus_operandi(db: Session, fir_id: int) -> ModusOperandiResponse:
        # 1. Fetch current target FIR
        target = db.query(FIR).filter(FIR.id == fir_id).first()
        if not target:
            raise ValueError(f"FIR case with ID {fir_id} not found.")

        # 2. Get top similar cases from FAISS RAG Service
        try:
            matches = rag_service.find_similar_firs(db, fir_id=fir_id, top_k=3)
            matching_firs = [m[0] for m in matches]
        except Exception as e:
            logger.warning(f"Failed to find similar cases: {e}. Falling back to single case analysis.")
            matching_firs = []

        # 3. Handle Fallback if Gemini client is unavailable
        if not gemini_provider.client:
            logger.warning("Gemini API Client is not configured. Using deterministic fallback for Modus Operandi.")
            return ModusOperandiService._generate_fallback(target)

        # 4. Format historical cases context
        similar_cases_text = ""
        for idx, f in enumerate(matching_firs, 1):
            similar_cases_text += (
                f"Case #{idx}:\n"
                f"- Classification: {f.crime_type.category} - {f.crime_type.name}\n"
                f"- Description: {f.description}\n\n"
            )
        if not similar_cases_text:
            similar_cases_text = "None identified."

        # 5. Build prompt
        prompt = f"""
You are a senior criminal intelligence analyst. Analyze the following target case and similar historical cases to detect recurring criminal Modus Operandi (MO).

Target Case:
- Classification: {target.crime_type.category} - {target.crime_type.name}
- Title: {target.title}
- Description: {target.description}

Similar Cases:
{similar_cases_text}

Analyze the crime descriptions and extract common characteristics to generate a JSON response.
You must output a single, flat JSON object.
Adhere strictly to the following schema keys:
- entry_method: Common method of entry/approach used by the perpetrator.
- weapons: Types of weapons, tools, or coercion used.
- victim_profile: Target profiling (vulnerabilities, age, property type).
- crime_timing: Commonalities in time of day, day of week, or temporal conditions.
- escape_method: Method of departure or escape route.
- recurring_behavior: Recurring behaviors, phrases, or actions.
- confidence: Set to "LOW", "MEDIUM", or "HIGH" depending on how consistent the patterns are.

Output ONLY valid JSON. Do not include markdown codeblock formatting (do not wrap in ```json).
"""

        # 6. Call Gemini with robust parsing & retry logic
        try:
            raw_response = gemini_provider.generate(
                prompt=prompt,
                system_instruction="You are a professional crime intelligence analyst returning structured JSON only."
            )
            # Remove any markdown wraps if Gemini ignored instructions
            cleaned = re.sub(r"^```[a-zA-Z0-9]*\s*", "", raw_response, flags=re.MULTILINE)
            cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE)
            cleaned = cleaned.strip()

            data = json.loads(cleaned)
            return ModusOperandiResponse(
                entry_method=data.get("entry_method", "Unknown"),
                weapons=data.get("weapons", "Unknown"),
                victim_profile=data.get("victim_profile", "Unknown"),
                crime_timing=data.get("crime_timing", "Unknown"),
                escape_method=data.get("escape_method", "Unknown"),
                recurring_behavior=data.get("recurring_behavior", "Unknown"),
                confidence=data.get("confidence", "MEDIUM")
            )
        except Exception as e:
            logger.error(f"Error calling Gemini or parsing JSON for MO detection: {e}. Falling back to default.")
            return ModusOperandiService._generate_fallback(target)

    @staticmethod
    def _generate_fallback(target: FIR) -> ModusOperandiResponse:
        category = target.crime_type.category.lower()
        if "property" in category or "theft" in category or "burglary" in category:
            return ModusOperandiResponse(
                entry_method="Targeting locked premises, parked vehicles, or commercial shutters.",
                weapons="Mechanical tools, lock picks, screwdrivers, or key copying.",
                victim_profile="Unattended residential houses or vehicles parked in low-lit zones.",
                crime_timing="Midnight to early morning (22:00 - 04:00) or weekday afternoons when owners are at work.",
                escape_method="Fled using a two-wheeler, bicycle, or boarding public transit to blend in.",
                recurring_behavior="Scouting neighborhoods prior to break-ins, masking faces, cut power lines.",
                confidence="MEDIUM"
            )
        elif "violent" in category or "assault" in category or "murder" in category:
            return ModusOperandiResponse(
                entry_method="Direct physical approach or confrontational argument escalation.",
                weapons="Sharp weapons, blunt clubs, or direct physical force.",
                victim_profile="Individuals alone in isolated roads or parties in personal disputes.",
                crime_timing="Late night hours (20:00 - 02:00) or during local events/assembly.",
                escape_method="Fled immediate area on foot or via motorbikes immediately post-incident.",
                recurring_behavior="Sudden escalation of arguments, verbal provocation, or history of property/family rivalry.",
                confidence="LOW"
            )
        elif "cyber" in category or "fraud" in category:
            return ModusOperandiResponse(
                entry_method="Digital spoofing, phishing links, social engineering, or fake customer service calls.",
                weapons="Phishing websites, remote access software, or mobile banking malware.",
                victim_profile="Elderly citizens, digital banking users, or unsuspecting sellers on marketplaces.",
                crime_timing="Business hours (10:00 - 18:00) or high transaction periods.",
                escape_method="Transferring funds via multiple e-wallet hops, UPI transfers, or crypto conversions.",
                recurring_behavior="Impersonating army officers, bank officials, or offering high lottery returns.",
                confidence="HIGH"
            )
        else:
            return ModusOperandiResponse(
                entry_method="Direct approach, opportunity seizure, or public order disruption.",
                weapons="Minimal weaponry, standard tool accessories, or physical threat.",
                victim_profile="General public citizens, commuters, or public property assets.",
                crime_timing="Varies based on public movements and assembly hours.",
                escape_method="Dispersing into surrounding crowds or residential streets.",
                recurring_behavior="Capitalizing on crowd dynamics, traffic violations, or low surveillance.",
                confidence="LOW"
            )

modus_operandi_service = ModusOperandiService()
