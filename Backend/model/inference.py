"""
Batch inference for the Multi-Task NLP model.
Outputs structured JSON for each input text.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import torch
from transformers import AutoTokenizer

from .config import (
    ModelConfig,
    LABEL_MAPS,
    CLASSIFICATION_TASKS,
    REGRESSION_TASK,
)
from .model import MultiTaskModel


class MultiTaskPredictor:
    """
    High-level inference wrapper.

    Usage:
        predictor = MultiTaskPredictor("checkpoints/best_model.pt")
        results = predictor.predict(["Kal lockdown hoga sab ready raho"])
        print(json.dumps(results, indent=2, ensure_ascii=False))
    """

    def __init__(
        self,
        checkpoint_path: str | Path,
        config: ModelConfig | None = None,
        device: str | None = None,
    ):
        self.config = config or ModelConfig()

        # Device
        if device:
            self.device = torch.device(device)
        else:
            self.device = torch.device(
                "cuda" if torch.cuda.is_available()
                else "mps" if torch.backends.mps.is_available()
                else "cpu"
            )

        # Tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_name)

        # Model
        self.model = MultiTaskModel(self.config)
        state_dict = torch.load(checkpoint_path, map_location=self.device, weights_only=True)
        self.model.load_state_dict(state_dict)
        self.model.to(self.device)
        self.model.eval()

    # ------------------------------------------------------------------
    @torch.no_grad()
    def predict(
        self,
        texts: Union[str, List[str]],
        return_probabilities: bool = False,
    ) -> List[Dict[str, Any]]:
        """
        Run inference on one or more texts.

        Args:
            texts: A single string or list of strings.
            return_probabilities: If True, include per-class probabilities.

        Returns:
            List of dicts, one per input text:
            {
                "text": "...",
                "fear_signal": "High",
                "misinformation_risk": "Medium",
                "claim_type": "Unverified Claim",
                "political_bias": "Neutral",
                "language": "Hinglish",
                "risk_score": 0.72,
                "probabilities": { ... }   # optional
            }
        """
        if isinstance(texts, str):
            texts = [texts]

        # Tokenize batch
        encoding = self.tokenizer(
            texts,
            max_length=self.config.max_length,
            padding=True,
            truncation=True,
            return_tensors="pt",
        )
        input_ids = encoding["input_ids"].to(self.device)
        attention_mask = encoding["attention_mask"].to(self.device)

        # Forward pass
        outputs = self.model(input_ids, attention_mask)

        # Decode predictions
        results: List[Dict[str, Any]] = []
        batch_size = input_ids.size(0)

        for i in range(batch_size):
            result: Dict[str, Any] = {"text": texts[i]}

            # Classification predictions
            probs_dict: Dict[str, Dict[str, float]] = {}
            for task in CLASSIFICATION_TASKS:
                logits = outputs[task][i]
                probabilities = torch.softmax(logits, dim=-1)
                pred_idx = probabilities.argmax().item()
                result[task] = LABEL_MAPS[task][pred_idx]

                if return_probabilities:
                    probs_dict[task] = {
                        label: round(probabilities[j].item(), 4)
                        for j, label in enumerate(LABEL_MAPS[task])
                    }

            # Regression prediction
            risk = outputs[REGRESSION_TASK][i].item()
            result[REGRESSION_TASK] = round(risk, 4)

            if return_probabilities:
                result["probabilities"] = probs_dict

            results.append(result)

        return results

    # ------------------------------------------------------------------
    def predict_single(
        self,
        text: str,
        return_probabilities: bool = False,
    ) -> Dict[str, Any]:
        """Convenience wrapper for a single text."""
        return self.predict([text], return_probabilities=return_probabilities)[0]


# ──────────────────────────────────────────────
# CLI quick test
# ──────────────────────────────────────────────

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Multi-Task Model Inference")
    parser.add_argument("--checkpoint", type=str, required=True, help="Path to model checkpoint")
    parser.add_argument("--text", type=str, nargs="+", required=True, help="Text(s) to classify")
    parser.add_argument("--probs", action="store_true", help="Include per-class probabilities")
    args = parser.parse_args()

    predictor = MultiTaskPredictor(args.checkpoint)
    results = predictor.predict(args.text, return_probabilities=args.probs)
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
