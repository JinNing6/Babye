import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from brain.models import InteractionLog, CognitiveNode, Base

logger = logging.getLogger("Hippocampus")

def get_db_url(agent_id):
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", f"babye_{agent_id}.db")
    return f"sqlite:///{db_path}"

class Hippocampus:
    """
    The Brain's Memory Consolidation Center.
    P8: Lazy ChromaDB initialization to avoid ONNX model loading freeze.
    Falls back gracefully if ChromaDB is unavailable.
    """
    def __init__(self, agent_id="genesis"):
        self.agent_id = agent_id
        db_url = get_db_url(agent_id)
        self.sql_engine = create_engine(db_url, connect_args={"check_same_thread": False})
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.sql_engine)
        Base.metadata.create_all(bind=self.sql_engine)
        
        self._chroma_client = None
        self._experience_pool = None
        self._chroma_available = True
        logger.info("[Hippocampus] SQLite ready. ChromaDB deferred.")

    def _get_chroma(self):
        """Lazy-init ChromaDB. Returns the collection or None if unavailable."""
        if not self._chroma_available:
            return None
        if self._experience_pool is not None:
            return self._experience_pool
        try:
            import chromadb
            chroma_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", f"chroma_{self.agent_id}")
            self._chroma_client = chromadb.PersistentClient(path=chroma_path)
            self._experience_pool = self._chroma_client.get_or_create_collection("live_experience_pool")
            logger.info("[Hippocampus] ChromaDB online.")
            return self._experience_pool
        except Exception as e:
            logger.warning(f"[Hippocampus] ChromaDB unavailable: {e}. Running without vector memory.")
            self._chroma_available = False
            return None

    def encode_memory(self, event_type: str, content: str, metadata: dict = None):
        """Atomically saves to SQLite. Vector indexing is best-effort."""
        db = self.SessionLocal()
        try:
            log_entry = InteractionLog(
                event_type=event_type,
                content=content,
                metadata_json=metadata
            )
            db.add(log_entry)
            db.commit()
            db.refresh(log_entry)
            sql_id = log_entry.id
        finally:
            db.close()
        
        # Best-effort vector indexing
        pool = self._get_chroma()
        if pool is not None:
            try:
                meta = metadata or {}
                flat_meta = {k: str(v) for k, v in meta.items()}
                flat_meta["event_type"] = event_type
                flat_meta["sql_id"] = sql_id
                pool.add(
                    documents=[content],
                    metadatas=[flat_meta],
                    ids=[f"log_{sql_id}"]
                )
            except Exception:
                pass
        
        return sql_id

    def recall(self, query: str, n_results: int = 5):
        """Retrieval from vector memory (RAG). Returns empty if ChromaDB unavailable."""
        pool = self._get_chroma()
        if pool is None:
            return {"documents": [[]], "metadatas": [[]]}
        try:
            return pool.query(query_texts=[query], n_results=n_results)
        except Exception:
            return {"documents": [[]], "metadatas": [[]]}
