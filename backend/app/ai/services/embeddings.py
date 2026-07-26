import logging
from typing import List
from app.ai.providers.gemini_provider import gemini_provider

logger = logging.getLogger("app")

class EmbeddingsService:
    def get_embedding(self, text: str) -> List[float]:
        """
        Generates a 384-dimensional vector embedding for a single text string using Google GenAI.
        """
        if not text:
            return [0.0] * 384
        try:
            client = gemini_provider.client
            if not client:
                # Initialize Gemini provider client if not loaded
                gemini_provider.generate("ping")
                client = gemini_provider.client
                if not client:
                    raise ValueError("Gemini client is not initialized.")

            from google.genai import types
            response = client.models.embed_content(
                model="models/gemini-embedding-2",
                contents=text,
                config=types.EmbedContentConfig(
                    output_dimensionality=384
                )
            )
            if not response.embeddings:
                raise ValueError("No embeddings returned from Gemini API.")
            return response.embeddings[0].values
        except Exception as e:
            logger.error(f"Error encoding text embedding with Gemini: {e}")
            raise RuntimeError(f"Embedding encoding error: {str(e)}")

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generates dense vector embeddings for a batch of text strings using Google GenAI.
        """
        if not texts:
            return []
        try:
            client = gemini_provider.client
            if not client:
                # Initialize Gemini provider client if not loaded
                gemini_provider.generate("ping")
                client = gemini_provider.client
                if not client:
                    raise ValueError("Gemini client is not initialized.")

            from google.genai import types
            response = client.models.embed_content(
                model="models/gemini-embedding-2",
                contents=texts,
                config=types.EmbedContentConfig(
                    output_dimensionality=384
                )
            )
            if not response.embeddings:
                raise ValueError("No embeddings returned from Gemini API.")
            return [emb.values for emb in response.embeddings]
        except Exception as e:
            logger.error(f"Error encoding batch embeddings with Gemini: {e}")
            raise RuntimeError(f"Batch embedding encoding error: {str(e)}")

embeddings_service = EmbeddingsService()

