from typing import TypedDict, Optional
from pydantic import BaseModel, Field

class GenerateState(TypedDict):
    user_id: str
    query: str
    stream_output: str

class StructuredOutput(BaseModel):
    name: str = Field(..., description="User name")
    message: str = Field(..., description="AI response message")

class ChatRequest(BaseModel):
    query: str
    thread_id: Optional[str] = None  
