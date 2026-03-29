from sqlalchemy import Column, Integer, String, DateTime, Text, JSON
from sqlalchemy.orm import declarative_base
from datetime import datetime, timezone

Base = declarative_base()

class InteractionLog(Base):
    __tablename__ = "interaction_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    event_type = Column(String(50)) # e.g., 'observation', 'thought', 'action', 'reflection'
    content = Column(Text)
    metadata_json = Column(JSON, nullable=True) # Any additional context
    
class CognitiveNode(Base):
    __tablename__ = "cognitive_nodes"

    id = Column(Integer, primary_key=True, index=True)
    concept_name = Column(String(255), unique=True, index=True)
    description = Column(Text)
    confidence_score = Column(Integer, default=50) # 0 to 100
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
