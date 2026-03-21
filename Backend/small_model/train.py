"""
Training script for the Multi-Task NLP model.

Usage:
    python -m model.train                          # defaults
    python -m model.train --epochs 15 --lr 3e-5    # override
"""

import argparse
import json
import os
import sys
from pathlib import Path

import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.utils.data import DataLoader, random_split
from transformers import AutoTokenizer, get_linear_schedule_with_warmup

from .config import (
    ModelConfig,
    CLASSIFICATION_TASKS,
    REGRESSION_TASK,
    LABEL_MAPS,
    NUM_CLASSES,
)
from .model import MultiTaskModel
from .dataset import MultiTaskDataset


# ──────────────────────────────────────────────
# Loss Computation
# ──────────────────────────────────────────────

def compute_loss(
    outputs: dict[str, torch.Tensor],
    batch: dict[str, torch.Tensor],
    config: ModelConfig,
) -> tuple[torch.Tensor, dict[str, float]]:
    """Compute the weighted multi-task loss."""

    loss_fns_ce = {task: nn.CrossEntropyLoss() for task in CLASSIFICATION_TASKS}
    loss_fn_mse = nn.MSELoss()

    total_loss = torch.tensor(0.0, device=outputs[REGRESSION_TASK].device)
    loss_details: dict[str, float] = {}

    # Classification losses
    for task in CLASSIFICATION_TASKS:
        if task in batch:
            task_loss = loss_fns_ce[task](outputs[task], batch[task])
            weighted = config.loss_weights[task] * task_loss
            total_loss = total_loss + weighted
            loss_details[task] = task_loss.item()

    # Regression loss
    if REGRESSION_TASK in batch:
        reg_loss = loss_fn_mse(outputs[REGRESSION_TASK], batch[REGRESSION_TASK])
        weighted = config.loss_weights[REGRESSION_TASK] * reg_loss
        total_loss = total_loss + weighted
        loss_details[REGRESSION_TASK] = reg_loss.item()

    loss_details["total"] = total_loss.item()
    return total_loss, loss_details


# ──────────────────────────────────────────────
# Accuracy Helpers
# ──────────────────────────────────────────────

def compute_accuracy(
    outputs: dict[str, torch.Tensor],
    batch: dict[str, torch.Tensor],
) -> dict[str, float]:
    """Per-task accuracy for classification heads."""
    accs: dict[str, float] = {}
    for task in CLASSIFICATION_TASKS:
        if task in batch:
            preds = outputs[task].argmax(dim=-1)
            correct = (preds == batch[task]).float().mean().item()
            accs[task] = correct
    return accs


# ──────────────────────────────────────────────
# Training Loop
# ──────────────────────────────────────────────

def train(config: ModelConfig | None = None):
    if config is None:
        config = ModelConfig()

    # Device ──────────────────────────────────────
    device = torch.device(
        "cuda" if torch.cuda.is_available()
        else "mps" if torch.backends.mps.is_available()
        else "cpu"
    )
    config.device = str(device)
    print(f"🔧  Device: {device}")

    # Tokenizer ───────────────────────────────────
    tokenizer = AutoTokenizer.from_pretrained(config.model_name)

    # Dataset / Splits ────────────────────────────
    dataset = MultiTaskDataset(config.data_path, config=config, tokenizer=tokenizer)
    val_size = max(1, int(0.15 * len(dataset)))
    train_size = len(dataset) - val_size
    train_ds, val_ds = random_split(dataset, [train_size, val_size])

    train_loader = DataLoader(train_ds, batch_size=config.batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=config.batch_size)

    print(f"📂  Train: {train_size}  |  Val: {val_size}")

    # Model ───────────────────────────────────────
    model = MultiTaskModel(config).to(device)
    params = model.count_parameters()
    print(f"🧠  Parameters: {params['trainable']:,} trainable / {params['total']:,} total")

    # Optimizer + Scheduler ───────────────────────
    optimizer = AdamW(
        model.parameters(),
        lr=config.learning_rate,
        weight_decay=config.weight_decay,
    )
    total_steps = len(train_loader) * config.epochs
    warmup_steps = int(total_steps * config.warmup_ratio)
    scheduler = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=warmup_steps,
        num_training_steps=total_steps,
    )

    # Training ────────────────────────────────────
    best_val_loss = float("inf")
    os.makedirs(config.save_dir, exist_ok=True)

    for epoch in range(1, config.epochs + 1):
        # — Train —
        model.train()
        epoch_loss = 0.0
        for step, batch in enumerate(train_loader, 1):
            batch = {k: v.to(device) for k, v in batch.items()}
            outputs = model(batch["input_ids"], batch["attention_mask"])
            loss, details = compute_loss(outputs, batch, config)

            loss.backward()

            if step % config.gradient_accumulation_steps == 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad()

            epoch_loss += loss.item()

        avg_train_loss = epoch_loss / len(train_loader)

        # — Validate —
        model.eval()
        val_loss = 0.0
        val_accs: dict[str, list[float]] = {t: [] for t in CLASSIFICATION_TASKS}

        with torch.no_grad():
            for batch in val_loader:
                batch = {k: v.to(device) for k, v in batch.items()}
                outputs = model(batch["input_ids"], batch["attention_mask"])
                loss, _ = compute_loss(outputs, batch, config)
                val_loss += loss.item()

                accs = compute_accuracy(outputs, batch)
                for t, a in accs.items():
                    val_accs[t].append(a)

        avg_val_loss = val_loss / max(len(val_loader), 1)
        acc_summary = {
            t: f"{sum(v)/max(len(v),1):.2%}" for t, v in val_accs.items() if v
        }

        print(
            f"Epoch {epoch:02d}/{config.epochs}  "
            f"train_loss={avg_train_loss:.4f}  "
            f"val_loss={avg_val_loss:.4f}  "
            f"accs={acc_summary}"
        )

        # Checkpoint best
        if avg_val_loss < best_val_loss:
            best_val_loss = avg_val_loss
            ckpt_path = Path(config.save_dir) / "best_model.pt"
            torch.save(model.state_dict(), ckpt_path)
            print(f"   ✅ Saved best model → {ckpt_path}")

    # Save final
    final_path = Path(config.save_dir) / "final_model.pt"
    torch.save(model.state_dict(), final_path)
    print(f"\n🏁  Training complete. Final model → {final_path}")

    return model


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Train Multi-Task NLP Model")
    parser.add_argument("--data", type=str, default=None, help="Path to dataset")
    parser.add_argument("--epochs", type=int, default=None)
    parser.add_argument("--lr", type=float, default=None)
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--model", type=str, default=None)
    parser.add_argument("--save-dir", type=str, default=None)
    parser.add_argument("--max-length", type=int, default=None)
    args = parser.parse_args()

    # Create config and only override if args are provided
    kwargs = {k: v for k, v in vars(args).items() if v is not None}
    
    # Map argparse names to config names
    if "data" in kwargs:
        kwargs["data_path"] = kwargs.pop("data")
    if "lr" in kwargs:
        kwargs["learning_rate"] = kwargs.pop("lr")
    if "model" in kwargs:
        kwargs["model_name"] = kwargs.pop("model")

    config = ModelConfig(**kwargs)

    train(config)


if __name__ == "__main__":
    main()
