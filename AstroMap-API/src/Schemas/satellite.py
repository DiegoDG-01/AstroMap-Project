from datetime import datetime
from pydantic import BaseModel


class Satellite(BaseModel):
    Name: str
    TLE_Line_1: str
    TLE_Line_2: str
    Date_Time: datetime
