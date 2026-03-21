import asyncio
from typing import Dict, Any

async def analyze_message(text: str) -> Dict[str, Any]:
    """
    Placeholder AI model integration designed to be easily pluggable with real ML PyTorch instances.
    Simulates a slight delay of 100-200ms.
    """
    await asyncio.sleep(0.15)
    
    text_lower = text.lower()
    
    # Basic structured placeholder inference
    is_high_risk = any(keyword in text_lower for keyword in ["riot", "bomb", "kill", "attack", "mar", "hoga"])
    is_med_risk = any(keyword in text_lower for keyword in ["fake", "lie", "bjp", "tmc", "scam"])
    
    if is_high_risk:
        return {
            "fear_signal": "High",
            "misinformation_risk": "High",
            "claim_type": "Prediction",
            "political_bias": "Unclear",
            "risk_score": 0.855,
            "explanation": "High risk terminology detected indicating potential offline harm."
        }
    elif is_med_risk:
        return {
            "fear_signal": "Medium",
            "misinformation_risk": "Medium",
            "claim_type": "Unverified Claim",
            "political_bias": "Pro-TMC" if "tmc" in text_lower else "Pro-BJP" if "bjp" in text_lower else "Neutral",
            "risk_score": 0.45,
            "explanation": "Text contains politically sensitive or unverified language."
        }
    else:
        return {
            "fear_signal": "Low",
            "misinformation_risk": "Low",
            "claim_type": "Opinion",
            "political_bias": "Neutral",
            "risk_score": 0.10,
            "explanation": "No significant risk patterns detected."
        }
