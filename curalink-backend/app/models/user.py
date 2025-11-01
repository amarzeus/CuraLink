from sqlalchemy import Column, String, Boolean, DateTime, Text, ARRAY, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    user_type = Column(String(20), nullable=False)  # 'patient' or 'researcher'
    first_name = Column(String(100))
    last_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    patient_profile = relationship("PatientProfile", back_populates="user", uselist=False)
    researcher_profile = relationship("ResearcherProfile", back_populates="user", uselist=False)

class PatientProfile(Base):
    __tablename__ = "patient_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    date_of_birth = Column(DateTime)
    location_city = Column(String(100))
    location_country = Column(String(100))
    medical_conditions = Column(ARRAY(String))
    symptoms = Column(Text)
    preferences = Column(Text)  # JSON string
    
    # Relationships
    user = relationship("User", back_populates="patient_profile")

class ResearcherProfile(Base):
    __tablename__ = "researcher_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    title = Column(String(100))
    institution = Column(String(200))
    specialties = Column(ARRAY(String))
    research_interests = Column(ARRAY(String))
    orcid_id = Column(String(50))
    researchgate_url = Column(Text)
    available_for_meetings = Column(Boolean, default=False)
    
    # Relationships
    user = relationship("User", back_populates="researcher_profile")
