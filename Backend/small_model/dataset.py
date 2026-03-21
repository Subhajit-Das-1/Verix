"""
PyTorch Dataset for multi-task training on code-mixed Indian text.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import torch
from torch.utils.data import Dataset
from transformers import AutoTokenizer

from .config import LABEL_TO_ID, CLASSIFICATION_TASKS, REGRESSION_TASK, ModelConfig


class MultiTaskDataset(Dataset):
    """
    Expects a JSON file (or list of dicts) where each sample looks like:

        {
            "text": "Kal lockdown hoga sab ready raho",
            "fear_signal": "High",
            "misinformation_risk": "High",
            "claim_type": "Unverified Claim",
            "political_bias": "Unclear",
            "language": "Hinglish",
            "risk_score": 0.9
        }
    """

    def __init__(
        self,
        data: str | Path | List[Dict[str, Any]],
        config: ModelConfig | None = None,
        tokenizer: Optional[AutoTokenizer] = None,
    ):
        if config is None:
            config = ModelConfig()

        # Load data --------------------------------------------------
        if isinstance(data, (str, Path)):
            import csv
            with open(data, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                self.samples = [row for row in reader]
        else:
            self.samples = data

        # Tokenizer ---------------------------------------------------
        self.tokenizer = tokenizer or AutoTokenizer.from_pretrained(config.model_name)
        self.max_length = config.max_length

    # ------------------------------------------------------------------
    def __len__(self) -> int:
        return len(self.samples)

    # ------------------------------------------------------------------
    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        sample = self.samples[idx]

        # Tokenize
        encoding = self.tokenizer(
            sample["text"],
            max_length=self.max_length,
            padding="max_length",
            truncation=True,
            return_tensors="pt",
        )

        item: Dict[str, torch.Tensor] = {
            "input_ids":      encoding["input_ids"].squeeze(0),
            "attention_mask": encoding["attention_mask"].squeeze(0),
        }

        # Classification labels
        for task in CLASSIFICATION_TASKS:
            if task in sample:
                label_str = sample[task]
                item[task] = torch.tensor(LABEL_TO_ID[task][label_str], dtype=torch.long)

        # Regression label
        if REGRESSION_TASK in sample:
            item[REGRESSION_TASK] = torch.tensor(
                float(sample[REGRESSION_TASK]), dtype=torch.float
            )

        return item
