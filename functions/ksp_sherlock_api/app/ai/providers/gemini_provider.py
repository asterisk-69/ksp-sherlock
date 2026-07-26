import os
import logging
from typing import Optional
from google import genai
from google.genai.errors import APIError
from app.core.config import settings

logger = logging.getLogger("app")

class GeminiProvider:
    def __init__(self):
        # Retrieve GEMINI_API_KEY from settings or environment
        self.api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY is not set. AI features will require configuration.")
            self.client = None
        else:
            try:
                # The modern Google GenAI Client
                self.client = genai.Client(api_key=self.api_key)
                logger.info("Gemini provider initialized successfully with GEMINI_API_KEY.")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini Client: {e}")
                self.client = None

    def generate(self, prompt: str, system_instruction: Optional[str] = None) -> str:
        """
        Queries gemini-3.5-flash with connection error fallback logic.
        """
        if not self.client:
            # Check environment again in case it was set dynamically
            self.api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY")
            if self.api_key:
                try:
                    self.client = genai.Client(api_key=self.api_key)
                except Exception as e:
                    logger.error(f"Dynamic initialization of Gemini client failed: {e}")
            
            if not self.client:
                raise ValueError("GEMINI_API_KEY is missing or invalid. Please configure GEMINI_API_KEY.")

        models_to_try = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.6-flash"]
        last_error = None

        for model_name in models_to_try:
            try:
                kwargs = {
                    "model": model_name,
                    "contents": prompt,
                }
                if system_instruction:
                    from google.genai import types
                    kwargs["config"] = types.GenerateContentConfig(
                        system_instruction=system_instruction
                    )

                response = self.client.models.generate_content(**kwargs)
                return response.text or ""
            except APIError as e:
                logger.warning(f"Gemini model {model_name} failed: {e}. Trying fallback...")
                last_error = RuntimeError(f"Gemini API Error: {e.message}")
            except Exception as e:
                logger.warning(f"Unhandled error during Gemini call to {model_name}: {e}. Trying fallback...")
                last_error = RuntimeError(f"AI Provider Error: {str(e)}")

        raise last_error or ValueError("All fallback models failed.")

gemini_provider = GeminiProvider()
