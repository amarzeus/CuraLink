from sqlalchemy import Column, String, DateTime, Text, ARRAY, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class ClinicalTrial(Base):
    __tablename__ = "clinical_trials"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    nct_id = Column(String(50), unique=True, index=True)
    title = Column(Text, nullable=False)
    description = Column(Text)
    phase = Column(String(20))
    status = Column(String(50))
    recruitment_status = Column(String(50))
    conditions = Column(ARRAY(String))
    interventions = Column(ARRAY(String))
    locations = Column(Text)  # JSON string
    sponsor = Column(String(200))
    start_date = Column(DateTime)
    completion_date = Column(DateTime)
    contact_email = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
