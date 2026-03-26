from datetime import datetime
from pydantic import BaseModel


class Map(BaseModel):
    MapUID: str
    UserID: str
    Location: str
    Date_Time: datetime
    Design: dict
