import json
import logging
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import sessionmaker, declarative_base

DB_URL = "sqlite:///babye.db"
logger = logging.getLogger("Amygdala")

AmygdalaBase = declarative_base()

class EmotionalWeight(AmygdalaBase):
    """Persistent emotional association: a keyword and its learned urgency/valence."""
    __tablename__ = "emotional_weights"
    id = Column(Integer, primary_key=True, index=True)
    keyword = Column(String(100), unique=True, index=True)
    urgency_weight = Column(Float, default=0.5)
    valence_weight = Column(Float, default=0.0)  # -1.0 (pain) to 1.0 (pleasure)
    encounter_count = Column(Integer, default=1)

class Amygdala:
    """
    The Emotional and Threat Assessment Center.
    NOW ADAPTIVE: emotional weights are learned from experience, not hardcoded.
    Uses a persistent database to store evolving emotional associations.
    """
    def __init__(self):
        self.engine = create_engine(DB_URL, connect_args={"check_same_thread": False})
        AmygdalaBase.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self._seed_instincts()
    
    def _seed_instincts(self):
        """Seed innate survival instincts (like a newborn's reflexes)."""
        db = self.SessionLocal()
        try:
            innate = [
                ("danger", 0.9, -0.8), ("error", 0.7, -0.5), ("pain", 0.9, -0.9),
                ("help", 0.6, -0.3), ("alert", 0.8, -0.4),
                ("success", 0.2, 0.8), ("good", 0.1, 0.7), ("learn", 0.3, 0.6),
                ("happy", 0.1, 0.9), ("love", 0.2, 0.9),
                ("fail", 0.5, -0.6), ("hate", 0.4, -0.7), ("stop", 0.6, -0.4),
            ]
            for keyword, urgency, valence in innate:
                exists = db.query(EmotionalWeight).filter(EmotionalWeight.keyword == keyword).first()
                if not exists:
                    db.add(EmotionalWeight(keyword=keyword, urgency_weight=urgency, valence_weight=valence))
            db.commit()
        finally:
            db.close()
        
    def evaluate(self, stimulus: str) -> dict:
        """
        Evaluate a stimulus using LEARNED emotional weights, not hardcoded lookups.
        Returns aggregated urgency and valence from all matching keywords.
        """
        db = self.SessionLocal()
        try:
            stimulus_lower = stimulus.lower()
            all_weights = db.query(EmotionalWeight).all()
            
            total_urgency = 0.1  # Baseline: existence is mildly urgent
            total_valence = 0.0  # Neutral baseline
            match_count = 0
            
            for w in all_weights:
                if w.keyword in stimulus_lower:
                    total_urgency = max(total_urgency, w.urgency_weight)
                    total_valence += w.valence_weight
                    match_count += 1
                    # Track encounters for future adaptation
                    w.encounter_count += 1
            
            if match_count > 0:
                total_valence = max(-1.0, min(1.0, total_valence / match_count))
            
            db.commit()
            return {"urgency": round(total_urgency, 2), "valence": round(total_valence, 2), "matches": match_count}
        finally:
            db.close()
    
    def adapt(self, keyword: str, urgency_delta: float = 0.0, valence_delta: float = 0.0):
        """
        Adapt emotional response to a keyword based on experience.
        - Desensitization: lower urgency if a 'danger' turned out harmless
        - Sensitization: raise urgency if something proved truly dangerous
        - Reward/Punishment: adjust valence based on outcomes
        """
        db = self.SessionLocal()
        try:
            weight = db.query(EmotionalWeight).filter(EmotionalWeight.keyword == keyword).first()
            if weight:
                weight.urgency_weight = max(0.0, min(1.0, weight.urgency_weight + urgency_delta))
                weight.valence_weight = max(-1.0, min(1.0, weight.valence_weight + valence_delta))
                logger.info(f"[Amygdala] Adapted '{keyword}': urgency={weight.urgency_weight:.2f}, valence={weight.valence_weight:.2f}")
            else:
                # New emotional association learned from experience
                new_weight = EmotionalWeight(
                    keyword=keyword,
                    urgency_weight=max(0.0, min(1.0, 0.5 + urgency_delta)),
                    valence_weight=max(-1.0, min(1.0, valence_delta))
                )
                db.add(new_weight)
                logger.info(f"[Amygdala] New emotion learned: '{keyword}'")
            db.commit()
        finally:
            db.close()
