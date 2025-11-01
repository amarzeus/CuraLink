# Database models
from app.models.user import User, PatientProfile, ResearcherProfile
from app.models.trial import ClinicalTrial
from app.models.publication import Publication
from app.models.forum import Forum, ForumPost
from app.models.interaction import Favorite, Connection, MeetingRequest

__all__ = [
    "User",
    "PatientProfile", 
    "ResearcherProfile",
    "ClinicalTrial",
    "Publication",
    "Forum",
    "ForumPost",
    "Favorite",
    "Connection",
    "MeetingRequest"
]
