import os
import json
import logging
from typing import List, Tuple, Dict, Any
from sqlalchemy.orm import Session
from app.models.fir import FIR
from app.ai.services.embeddings import embeddings_service
from app.ai.providers import gemini_provider
from app.ai.prompts.templates import SIMILARITY_EXPLANATION_PROMPT

logger = logging.getLogger("app")

class RAGService:
    def __init__(self):
        self.index_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        self.index_path = os.path.join(self.index_dir, "faiss_index.bin")
        self.ids_path = os.path.join(self.index_dir, "faiss_ids.json")
        self._index = None
        self._fir_ids = []

    def _ensure_data_dir(self):
        os.makedirs(self.index_dir, exist_ok=True)

    def load_or_build_index(self, db: Session):
        """
        Loads the FAISS index from disk if it exists, otherwise queries all FIRs,
        generates embeddings, and writes the cache.
        """
        import faiss
        
        # If already loaded in memory, return
        if self._index is not None:
            return

        self._ensure_data_dir()

        if os.path.exists(self.index_path) and os.path.exists(self.ids_path):
            try:
                logger.info("Loading FAISS index and mappings from disk...")
                self._index = faiss.read_index(self.index_path)
                with open(self.ids_path, "r") as f:
                    self._fir_ids = json.load(f)
                logger.info(f"Loaded FAISS index containing {self._index.ntotal} vectors.")
                return
            except Exception as e:
                logger.error(f"Failed to load cached FAISS index: {e}. Rebuilding...")

        # Rebuild index
        try:
            logger.info("Querying FIRs for index generation...")
            # Query only necessary columns to minimize memory footprint
            firs = db.query(FIR.id, FIR.description).all()
            if not firs:
                logger.warning("No FIRs found in the database. Initializing empty FAISS index.")
                self._index = faiss.IndexFlatL2(384)
                self._fir_ids = []
                return

            logger.info(f"Generating embeddings for {len(firs)} FIR descriptions...")
            descriptions = [f.description for f in firs]
            ids = [f.id for f in firs]

            # Generate batch embeddings (384-dimensional vectors)
            vectors_list = embeddings_service.get_embeddings(descriptions)
            
            import numpy as np
            vectors = np.array(vectors_list, dtype=np.float32)

            logger.info("Building FAISS IndexFlatL2 index...")
            index = faiss.IndexFlatL2(384)
            index.add(vectors)

            # Write cache files
            faiss.write_index(index, self.index_path)
            with open(self.ids_path, "w") as f:
                json.dump(ids, f)

            self._index = index
            self._fir_ids = ids
            logger.info(f"FAISS index built and cached successfully with {len(ids)} records.")
        except Exception as e:
            logger.error(f"Error building FAISS vector index: {e}")
            raise RuntimeError(f"FAISS index builder error: {str(e)}")

    def find_similar_firs(self, db: Session, fir_id: int, top_k: int = 5) -> List[Tuple[FIR, float]]:
        """
        Retrieves the top k structurally similar cases using L2 distance matching.
        """
        import numpy as np
        
        # Load or initialize
        self.load_or_build_index(db)

        if not self._fir_ids or self._index is None or self._index.ntotal == 0:
            return []

        # Find target FIR record
        target_fir = db.query(FIR).filter(FIR.id == fir_id).first()
        if not target_fir:
            raise ValueError(f"FIR case file with ID {fir_id} not found.")

        # Embed target text
        target_embedding = embeddings_service.get_embedding(target_fir.description)
        query_vector = np.array([target_embedding], dtype=np.float32)

        # Search for top_k + 1 (since target case itself is in index)
        search_k = min(top_k + 1, len(self._fir_ids))
        distances, indices = self._index.search(query_vector, search_k)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:
                continue
            
            matched_id = self._fir_ids[idx]
            # Exclude the target case itself
            if matched_id == fir_id:
                continue
            
            matched_fir = db.query(FIR).filter(FIR.id == matched_id).first()
            if matched_fir:
                results.append((matched_fir, float(dist)))

        # Return top_k matching cases
        return results[:top_k]

    def explain_similarity(self, target_fir: FIR, matching_firs: List[FIR]) -> str:
        """
        Calls Gemini to explain WHY these matching cases are similar.
        """
        if not matching_firs:
            return "No similar historical cases were identified for comparison."

        # Format historical profiles
        matching_profiles = []
        for idx, fir in enumerate(matching_firs, 1):
            suspects_list = ", ".join([s.name for s in fir.suspects]) if fir.suspects else "None"
            profile = (
                f"CASE MATCH #{idx}:\n"
                f"- FIR Number: {fir.fir_number}\n"
                f"- Classification: {fir.crime_type.category} - {fir.crime_type.name}\n"
                f"- Title: {fir.title}\n"
                f"- Location: {fir.station.name} ({fir.district.name})\n"
                f"- Description: {fir.description}\n"
                f"- Suspects: {suspects_list}\n"
            )
            matching_profiles.append(profile)

        matching_context = "\n".join(matching_profiles)
        target_suspects_list = ", ".join([s.name for s in target_fir.suspects]) if target_fir.suspects else "None"

        # Build prompt
        prompt = SIMILARITY_EXPLANATION_PROMPT.format(
            target_fir_number=target_fir.fir_number,
            target_crime_type=f"{target_fir.crime_type.category} - {target_fir.crime_type.name}",
            target_title=target_fir.title,
            target_station=target_fir.station.name,
            target_district=target_fir.district.name,
            target_description=target_fir.description,
            target_suspects=target_suspects_list,
            matching_cases=matching_context
        )

        try:
            # Query Gemini
            explanation = gemini_provider.generate(
                prompt=prompt,
                system_instruction="You are a professional crime intelligence analyst explaining crime matches."
            )
            return explanation
        except Exception as e:
            logger.error(f"Error generating similarity explanation from LLM: {e}")
            return f"Retrieved {len(matching_firs)} semantically similar case files. AI explanation generated failure: {str(e)}"

rag_service = RAGService()
