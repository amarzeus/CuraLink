from pydantic import BaseModel
from datetime import datetime

class FavoriteCreate(BaseModel):
    item_type: str  # 'trial', 'publication', 'expert'
    item_id: str

class FavoriteResponse(BaseModel):
    id: str
    item_type: str
    item_id: str
    created_at: datetime
