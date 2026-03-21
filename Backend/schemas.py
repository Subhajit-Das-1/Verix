from pydantic import BaseModel
from typing import Optional

class AnalysisResult(BaseModel):
    fear_signal: str
    misinformation_risk: str
    claim_type: str
    political_bias: str
    risk_score: float
    explanation: str
    is_hate_speech: bool = False

class MessagePayload(BaseModel):
    text: str

class ChatMessage(BaseModel):
    id: str
    sender: str
    text: str
    analysis: Optional[AnalysisResult] = None
    timestamp: str
