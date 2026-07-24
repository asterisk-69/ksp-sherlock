import logging
from typing import List

logger = logging.getLogger("app")

class EmbeddingsService:
    def __init__(self):
        self._model = None

    @property
    def model(self):
        """
        Lazy-loads the sentence-transformers model.
        """
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                logger.info("Initializing SentenceTransformer model 'all-MiniLM-L6-v2'...")
                # all-MiniLM-L6-v2 maps sentences to a 384-dimensional dense vector space
                self._model = SentenceTransformer("all-MiniLM-L6-v2")
                logger.info("SentenceTransformer loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load sentence-transformers library or model: {e}")
                raise RuntimeError(f"Embedding service initialization error: {e}")
        return self._model

    def get_embedding(self, text: str) -> List[float]:
        """
        Generates a 384-dimensional vector embedding for a single text string.
        """
        if not text:
            return [0.0] * 384
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error encoding text embedding: {e}")
            raise RuntimeError(f"Embedding encoding error: {str(e)}")

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generates dense vector embeddings for a batch of text strings.
        """
        if not texts:
            return []
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Error encoding batch embeddings: {e}")
            raise RuntimeError(f"Batch embedding encoding error: {str(e)}")

embeddings_service = EmbeddingsService()
