"""
Multi-Task NLP Model for code-mixed Indian text.

Architecture
────────────
  Input Text
      ↓
  XLM-RoBERTa Encoder  (shared backbone)
      ↓
  [CLS] representation
      ↓  ↓  ↓  ↓  ↓  ↓
  Fear │ Misinfo │ Claim │ Bias │ Language │ Risk Score
  (3)  │  (3)    │  (4)  │ (5)  │   (3)    │  [0,1]
"""

import torch
import torch.nn as nn
from transformers import AutoModel

from .config import ModelConfig, NUM_CLASSES, CLASSIFICATION_TASKS, REGRESSION_TASK


class ClassificationHead(nn.Module):
    """Two-layer classification head with dropout."""

    def __init__(self, input_dim: int, hidden_dim: int, num_classes: int, dropout: float):
        super().__init__()
        self.net = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(input_dim, hidden_dim),
            nn.GELU(),
            nn.LayerNorm(hidden_dim),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class RegressionHead(nn.Module):
    """Two-layer regression head producing a scalar in [0, 1]."""

    def __init__(self, input_dim: int, hidden_dim: int, dropout: float):
        super().__init__()
        self.net = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(input_dim, hidden_dim),
            nn.GELU(),
            nn.LayerNorm(hidden_dim),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
            nn.Sigmoid(),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)


class MultiTaskModel(nn.Module):
    """
    Shared XLM-RoBERTa encoder with 5 classification heads + 1 regression head.

    Forward returns a dict:
        {
            "fear_signal":         Tensor[B, 3],
            "misinformation_risk": Tensor[B, 3],
            "claim_type":          Tensor[B, 4],
            "political_bias":      Tensor[B, 5],
            "language":            Tensor[B, 3],
            "risk_score":          Tensor[B],
        }
    """

    def __init__(self, config: ModelConfig | None = None):
        super().__init__()
        if config is None:
            config = ModelConfig()

        # ── Shared encoder ──────────────────────────
        self.encoder = AutoModel.from_pretrained(config.model_name)

        # Freeze bottom N layers for small-dataset fine-tuning (optional)
        # self._freeze_encoder_layers(n=6)

        # ── Classification heads ────────────────────
        self.classifiers = nn.ModuleDict({
            task: ClassificationHead(
                input_dim=config.hidden_size,
                hidden_dim=config.classifier_hidden,
                num_classes=NUM_CLASSES[task],
                dropout=config.dropout,
            )
            for task in CLASSIFICATION_TASKS
        })

        # ── Regression head ─────────────────────────
        self.regressor = RegressionHead(
            input_dim=config.hidden_size,
            hidden_dim=config.classifier_hidden,
            dropout=config.dropout,
        )

    # ------------------------------------------------------------------
    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor,
    ) -> dict[str, torch.Tensor]:
        # Shared representation: [CLS] token
        encoder_out = self.encoder(
            input_ids=input_ids,
            attention_mask=attention_mask,
        )
        cls_hidden = encoder_out.last_hidden_state[:, 0, :]  # [B, H]

        outputs: dict[str, torch.Tensor] = {}

        # Classification tasks
        for task, head in self.classifiers.items():
            outputs[task] = head(cls_hidden)

        # Regression task
        outputs[REGRESSION_TASK] = self.regressor(cls_hidden)

        return outputs

    # ------------------------------------------------------------------
    def _freeze_encoder_layers(self, n: int = 6):
        """Freeze the first `n` transformer layers (useful for small datasets)."""
        for param in self.encoder.embeddings.parameters():
            param.requires_grad = False
        for layer in self.encoder.encoder.layer[:n]:
            for param in layer.parameters():
                param.requires_grad = False

    # ------------------------------------------------------------------
    def count_parameters(self) -> dict[str, int]:
        """Return trainable vs total parameter counts."""
        total = sum(p.numel() for p in self.parameters())
        trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        return {"total": total, "trainable": trainable, "frozen": total - trainable}
