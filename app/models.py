from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    query: str = Field(..., description="The user input text")

class ChatResponse(BaseModel):
    status: str = Field(..., description="allowed | flagged | blocked | sanitized")
    reason: str = Field(..., description="Explanation of decision")
    sanitized_query: Optional[str] = Field(None, description="Modified query if applicable")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence in classification")
