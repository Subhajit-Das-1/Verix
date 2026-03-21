"""
Configuration for the Multi-Task NLP model.
Contains label maps, hyperparameters, and model settings.
"""

from dataclasses import dataclass, field
from typing import Dict, List


# ──────────────────────────────────────────────
# Label Definitions
# ──────────────────────────────────────────────

LABEL_MAPS: Dict[str, List[str]] = {
    "fear_signal":        ['Low', 'Medium', 'High'],
    "misinformation_risk": ['Low', 'Medium', 'High'],
    "claim_type":         ['Unverified Claim', 'Misleading', 'Fake News', 'Opinion', 'Satire', 'Factual', 'Rumor'],
    "political_bias":     ['Pro-BJP', 'Anti-BJP', 'Pro-Congress', 'Anti-Congress', 'Pro-Regional', 'Neutral', 'Unclear'],
    "language":           ['Hinglish', 'Banglish'],
}

# Reverse maps: label string → index
LABEL_TO_ID: Dict[str, Dict[str, int]] = {
    task: {label: idx for idx, label in enumerate(labels)}
    for task, labels in LABEL_MAPS.items()
}

# Number of classes per classification head
NUM_CLASSES: Dict[str, int] = {
    task: len(labels) for task, labels in LABEL_MAPS.items()
}

# All classification task names (order matters for consistency)
CLASSIFICATION_TASKS: List[str] = list(LABEL_MAPS.keys())

# Regression task name
REGRESSION_TASK: str = "risk_score"


# ──────────────────────────────────────────────
# Model / Training Hyperparameters
# ──────────────────────────────────────────────

@dataclass
class ModelConfig:
    """All tuneable knobs in one place."""

    # Transformer backbone
    model_name: str = "distilbert-base-multilingual-cased"
    max_length: int = 128

    # Training
    learning_rate: float = 3e-5
    weight_decay: float = 0.01
    epochs: int = 3
    batch_size: int = 8
    warmup_ratio: float = 0.1
    gradient_accumulation_steps: int = 2

    # Head-specific
    dropout: float = 0.3
    hidden_size: int = 768        # must match backbone
    classifier_hidden: int = 256  # intermediate dense in each head

    # Loss weights (tune to balance tasks)
    loss_weights: Dict[str, float] = field(default_factory=lambda: {
        "fear_signal":         1.0,
        "misinformation_risk": 1.0,
        "claim_type":          1.0,
        "political_bias":      1.0,
        "language":            1.0,
        "risk_score":          2.0,   # upweight regression
    })

    # Paths
    save_dir: str = "small_model/checkpoints"
    data_path: str = "misinformation_dataset.csv"

    # Device
    device: str = "cuda"  # auto-detected at runtime
