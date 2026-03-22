from pydantic import BaseModel
from typing import Optional, List

class AnalysisResult(BaseModel):
    fear_signal: str
    misinformation_risk: str
    claim_type: str
    political_bias: str
    risk_score: float
    explanation: List[str]
    corrective_info: List[str] = []
    is_hate_speech: bool = False

class MessagePayload(BaseModel):
    text: str

class ChatMessage(BaseModel):
    id: str
    sender: str
    text: str
    analysis: Optional[AnalysisResult] = None
    timestamp: str
