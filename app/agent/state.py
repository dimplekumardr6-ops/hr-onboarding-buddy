from pydantic import BaseModel
from typing import Optional

class HRState(BaseModel):
    question: str
    category: Optional[str] = None
    employee_id: str = "EMP_81"
    answer: str = ""