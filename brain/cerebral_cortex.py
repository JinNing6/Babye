import logging
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from brain.models import CognitiveNode, Base

import os

def get_db_url(agent_id):
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", f"babye_{agent_id}.db")
    return f"sqlite:///{db_path}"

logger = logging.getLogger("CerebralCortex")

class CerebralCortex:
    """
    The Cognitive Graph — structured knowledge that crystallizes from raw experience.
    Unlike the Hippocampus (raw memory stream), this stores CONCEPTS with confidence scores.
    This is where true learning happens: repeated exposure strengthens understanding.
    """
    def __init__(self, agent_id="genesis"):
        self.agent_id = agent_id
        db_url = get_db_url(agent_id)
        self.sql_engine = create_engine(db_url, connect_args={"check_same_thread": False})
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.sql_engine)
        # Ensure table exists
        Base.metadata.create_all(bind=self.sql_engine)
    
    def crystallize(self, concept_name: str, description: str, confidence_delta: int = 5) -> CognitiveNode:
        """
        Crystallize a concept from raw thought into structured knowledge.
        If the concept already exists, reinforce it (increase confidence).
        If new, create it with a low initial confidence.
        This is the core learning mechanism.
        """
        db = self.SessionLocal()
        try:
            existing = db.query(CognitiveNode).filter(CognitiveNode.concept_name == concept_name).first()
            if existing:
                # Reinforcement learning: repeated encounters strengthen the concept
                old_score = existing.confidence_score
                existing.confidence_score = min(100, existing.confidence_score + confidence_delta)
                existing.description = description  # Update with latest understanding
                db.commit()
                logger.info(f"[Cortex] Reinforced: '{concept_name}' confidence {old_score} -> {existing.confidence_score}")
                return existing
            else:
                # New concept: born with low confidence
                node = CognitiveNode(
                    concept_name=concept_name,
                    description=description,
                    confidence_score=max(10, confidence_delta)
                )
                db.add(node)
                db.commit()
                db.refresh(node)
                logger.info(f"[Cortex] New concept crystallized: '{concept_name}' (confidence={node.confidence_score})")
                return node
        except Exception as e:
            db.rollback()
            logger.error(f"[Cortex] Failed to crystallize '{concept_name}': {e}")
            return None
        finally:
            db.close()
    
    def introspect(self, limit: int = 10) -> list:
        """
        Return the top-N strongest concepts — this is the lifeform's 'worldview'.
        """
        db = self.SessionLocal()
        try:
            nodes = db.query(CognitiveNode).order_by(
                CognitiveNode.confidence_score.desc()
            ).limit(limit).all()
            result = [{"concept": n.concept_name, "confidence": n.confidence_score, "description": n.description} for n in nodes]
            return result
        finally:
            db.close()
    
    def count_concepts(self) -> int:
        db = self.SessionLocal()
        try:
            return db.query(CognitiveNode).count()
        finally:
            db.close()
