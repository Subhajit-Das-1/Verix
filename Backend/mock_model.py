"""
Placeholder AI model integration designed to be easily pluggable
with the real MultiTaskPredictor (model/inference.py) once a
checkpoint is available.

This mock implements comprehensive keyword-based detection covering:
 - Hindi/Hinglish abusive slang & profanity
 - Communal & hate-speech triggers
 - Threat / violence language
 - Misinformation & political keywords
 - English toxicity keywords

Each message gets a deterministic but UNIQUE analysis based on its content.
"""

import asyncio
import hashlib
import random
import re
from typing import Dict, Any, List, Tuple

# ──────────────────────────────────────────────
# Keyword Categories (scored independently)
# ──────────────────────────────────────────────

# Hindi / Hinglish abusive slang  (HIGH severity)
HINDI_ABUSE_HIGH: List[str] = [
    "mc", "bc", "bsdk", "bhosdike", "bhosdiwale", "bhosdiki",
    "madarchod", "behenchod", "chutiya", "chutiye", "gandu",
    "randi", "randwa", "harami", "haramkhor", "kutta", "kutte",
    "kutiya", "saale", "sale", "sala", "sali", "kamina",
    "kamini", "kamine", "gaandu", "lodu", "lode", "laude",
    "laudu", "jhatu", "jhaatu", "tatti", "ullu",
    "bewakoof", "gadha", "gadhe", "bhag", "bhaag",
]

# Hindi / Hinglish moderate abuse / insults (MEDIUM severity)
HINDI_ABUSE_MED: List[str] = [
    "pagal", "paagal", "buddhu", "nalayak", "nikamma",
    "nikammi", "beizzat", "badtameez", "bakwas",
    "bakwaas", "faltu", "wahiyat", "ghatiya", "lewra",
    "lewda", "hutt", "hatt", "chup", "chal hat",
    "nikal", "aukaat", "aukat", "kameena",
    "chamcha", "dalla", "dalal", "lukkha",
]

# Bengali abuse (for Banglish support claimed by the model)
BENGALI_ABUSE: List[str] = [
    "sala", "shala", "boka", "gadha", "haramjada",
    "chhagol", "nangta", "khanki", "magi", "magir",
    "banchod", "kuttar baccha",
]

# Communal / Hate speech triggers (HIGH severity)
COMMUNAL_TRIGGERS: List[str] = [
    "riot", "danga", "hindu", "muslim", "masjid", "mandir",
    "jihad", "jihadi", "kafir", "kaffir", "mlechha",
    "love jihad", "ghar wapsi", "anti-national", "deshdrohi",
    "pakistani", "terrorist", "atankwadi", "atanki",
    "nrc", "caa protest",
]

# Threat / Violence keywords (HIGH severity)
THREAT_KEYWORDS: List[str] = [
    "bomb", "kill", "maar", "marna", "maarna", "maaro",
    "attack", "hoga", "jalao", "jala do", "phod do",
    "phod", "tod do", "death", "maut", "khatam",
    "khatam karo", "udana", "uda do", "goli", "goli maaro",
    "war", "jung", "ladai", "katl", "qatl",
]

# Misinformation & Political keywords (MEDIUM severity)
POLITICAL_KEYWORDS: List[str] = [
    "bjp", "tmc", "congress", "aap", "modi", "mamata",
    "yogi", "kejriwal", "rahul", "amit shah",
    "fake", "fake news", "jhooth", "jhuth", "propaganda",
    "hoax", "scam", "fraud", "ghotala", "scandal",
    "corruption", "bhrashtachar", "rigged", "dhanda",
]

# English toxicity (HIGH severity)
ENGLISH_TOXICITY: List[str] = [
    "fuck", "shit", "bitch", "asshole", "bastard",
    "damn", "hell", "crap", "dick", "pussy",
    "motherfucker", "nigger", "faggot", "retard",
    "slut", "whore", "idiot", "stupid",
]


def _normalize(text: str) -> str:
    """Lowercase and strip extra whitespace for matching."""
    return re.sub(r'\s+', ' ', text.lower().strip())


def _count_matches(text: str, keywords: List[str]) -> Tuple[int, List[str]]:
    """Return count and list of matched keywords found in text."""
    matched = []
    for kw in keywords:
        # Use word-boundary matching for short keywords (≤3 chars)
        # and substring matching for longer ones
        if len(kw) <= 3:
            pattern = r'(?:^|\s|[^a-zA-Z])' + re.escape(kw) + r'(?:$|\s|[^a-zA-Z])'
            if re.search(pattern, text):
                matched.append(kw)
        else:
            if kw in text:
                matched.append(kw)
    return len(matched), matched


async def analyze_message(text: str) -> Dict[str, Any]:
    """
    Keyword-based mock analysis with rich, unique, and deterministic outputs.
    Designed to mimic the real MultiTaskPredictor output schema.
    """
    await asyncio.sleep(0.15)

    normalized = _normalize(text)

    # Seeded RNG for deterministic variance per message
    seed_val = int(hashlib.md5(text.encode('utf-8', errors='ignore')).hexdigest(), 16)
    rng = random.Random(seed_val)

    # ── Score each category ────────────────────────
    high_abuse_n, high_abuse_hits    = _count_matches(normalized, HINDI_ABUSE_HIGH)
    med_abuse_n, med_abuse_hits      = _count_matches(normalized, HINDI_ABUSE_MED)
    bengali_n, bengali_hits          = _count_matches(normalized, BENGALI_ABUSE)
    communal_n, communal_hits        = _count_matches(normalized, COMMUNAL_TRIGGERS)
    threat_n, threat_hits            = _count_matches(normalized, THREAT_KEYWORDS)
    political_n, political_hits      = _count_matches(normalized, POLITICAL_KEYWORDS)
    english_tox_n, english_tox_hits  = _count_matches(normalized, ENGLISH_TOXICITY)

    # Aggregate scores (weighted)
    abuse_score   = min(high_abuse_n * 0.25 + med_abuse_n * 0.12 + bengali_n * 0.18 + english_tox_n * 0.22, 1.0)
    threat_score  = min(threat_n * 0.30 + communal_n * 0.20, 1.0)
    misinfo_score = min(political_n * 0.15, 1.0)

    # Additional heuristics
    caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
    length_factor = min(len(text) / 300.0, 1.0)
    exclamation_count = text.count('!') + text.count('‼')

    heuristic_bump = (caps_ratio * 0.15) + (length_factor * 0.05) + min(exclamation_count * 0.03, 0.12)

    # Composite risk score (0 to 1)
    composite = (
        abuse_score * 0.40 +
        threat_score * 0.35 +
        misinfo_score * 0.15 +
        heuristic_bump * 0.10
    )
    # Add small deterministic variance
    composite += rng.uniform(-0.03, 0.05)
    composite = max(0.01, min(composite, 0.99))

    # All matched keywords for explanation
    all_hits = high_abuse_hits + med_abuse_hits + bengali_hits + communal_hits + threat_hits + political_hits + english_tox_hits

    # ── Determine classification labels ────────────
    # Fear Signal
    if composite >= 0.65 or threat_score >= 0.30:
        fear_signal = "High"
    elif composite >= 0.30 or abuse_score >= 0.20:
        fear_signal = "Medium"
    else:
        fear_signal = "Low"

    # Misinformation Risk
    if misinfo_score >= 0.25 or communal_n >= 2:
        misinfo_risk = "High"
    elif misinfo_score >= 0.10 or political_n >= 1:
        misinfo_risk = "Medium"
    else:
        misinfo_risk = "Low"

    # Claim Type
    if threat_n >= 1:
        claim_type = rng.choice(["Threat", "Call to Action", "Prediction"])
    elif political_n >= 1:
        claim_type = rng.choice(["Unverified Claim", "Rumor", "Fact Claim"])
    elif communal_n >= 1:
        claim_type = rng.choice(["Unverified Claim", "Conspiracy"])
    elif high_abuse_n >= 1 or english_tox_n >= 1:
        claim_type = rng.choice(["Opinion", "Hate Speech"])
    else:
        claim_type = rng.choice(["Opinion", "Statement", "Chatter", "Question"])

    # Political Bias
    if any(kw in normalized for kw in ["bjp", "modi", "yogi", "amit shah"]):
        political_bias = rng.choice(["Pro-BJP", "Anti-BJP"])
    elif any(kw in normalized for kw in ["tmc", "mamata"]):
        political_bias = rng.choice(["Pro-TMC", "Anti-TMC"])
    elif any(kw in normalized for kw in ["congress", "rahul"]):
        political_bias = "Anti-Establishment"
    elif any(kw in normalized for kw in ["aap", "kejriwal"]):
        political_bias = rng.choice(["Pro-AAP", "Neutral"])
    elif communal_n >= 1:
        political_bias = "Unclear"
    else:
        political_bias = "Neutral"

    # ── Generate rich explanation ──────────────────
    if len(all_hits) > 0:
        keyword_list = ", ".join(f'"{h}"' for h in all_hits[:5])
        explanations = [
            f"Detected {len(all_hits)} risk keyword(s): {keyword_list}.",
        ]
        if abuse_score >= 0.20:
            explanations.append("Abusive or profane language identified — elevated toxicity signal.")
        if threat_score >= 0.25:
            explanations.append("Threat or violence-related terms present — potential for offline harm.")
        if communal_n >= 1:
            explanations.append("Communally sensitive content detected — could incite tension.")
        if misinfo_score >= 0.10:
            explanations.append("Politically charged or unverified claims present.")
    else:
        # No keyword matches at all — truly low risk
        explanations = [rng.choice([
            "No significant risk patterns detected in this message.",
            "Routine conversational text, low priority for escalation.",
            "Text appears benign with no flagged terminology.",
            "Standard message — within safe variation bounds.",
        ])]

    return {
        "fear_signal": fear_signal,
        "misinformation_risk": misinfo_risk,
        "claim_type": claim_type,
        "political_bias": political_bias,
        "risk_score": round(composite, 4),
        "explanation": explanations,
        "corrective_info": _build_corrective_info(
            fear_signal, misinfo_risk, communal_n, threat_n, political_n
        ),
    }


def _build_corrective_info(
    fear: str, misinfo: str, communal_n: int, threat_n: int, political_n: int
) -> list[str]:
    """Generate corrective context hints for risky messages."""
    info: list[str] = []
    if misinfo == "High" or fear == "High":
        info.append("No official confirmation found for this claim.")
        if communal_n >= 1:
            info.append("Communal framing of civic issues is a known disinformation pattern.")
        if threat_n >= 1:
            info.append("Threatening language detected — consider flagging for moderation.")
        if political_n >= 1:
            info.append("Political claims should be verified against official sources.")
        info.append("This appears to be an unverified or misleading statement.")
    elif misinfo == "Medium":
        info.append("This claim could not be independently verified.")
    return info

