"""
Quick verification script — tests model instantiation, forward pass, and dataset loading.
Run from Backend/:  python -m model.verify
"""

import sys
import json
import torch
from pathlib import Path

def main():
    print("=" * 60)
    print("  Multi-Task NLP Model — Verification")
    print("=" * 60)

    # ── 1. Config ────────────────────────────────
    print("\n[1/5] Loading config...")
    from model.config import ModelConfig, LABEL_MAPS, NUM_CLASSES, CLASSIFICATION_TASKS
    config = ModelConfig()
    print(f"  ✅ Base model   : {config.model_name}")
    print(f"  ✅ Max length   : {config.max_length}")
    print(f"  ✅ Tasks         : {CLASSIFICATION_TASKS}")
    print(f"  ✅ Num classes   : {NUM_CLASSES}")

    # ── 2. Model ─────────────────────────────────
    print("\n[2/5] Building model...")
    from model.model import MultiTaskModel
    model = MultiTaskModel(config)
    params = model.count_parameters()
    print(f"  ✅ Total params  : {params['total']:,}")
    print(f"  ✅ Trainable     : {params['trainable']:,}")

    # ── 3. Forward pass with dummy input ─────────
    print("\n[3/5] Running forward pass (dummy input)...")
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(config.model_name)

    texts = [
        "Kal lockdown hoga sab ready raho",
        "TMC sarkar ne bohot kaam kiya hai",
    ]
    encoding = tokenizer(texts, max_length=config.max_length, padding=True, truncation=True, return_tensors="pt")
    model.eval()
    with torch.no_grad():
        outputs = model(encoding["input_ids"], encoding["attention_mask"])

    print(f"  ✅ Output keys   : {list(outputs.keys())}")
    for key, val in outputs.items():
        print(f"     {key:25s} → shape {tuple(val.shape)}")

    # ── 4. Dataset ───────────────────────────────
    print("\n[4/5] Loading dataset...")
    from model.dataset import MultiTaskDataset
    data_path = Path(__file__).resolve().parent / "data" / "dataset.json"
    if data_path.exists():
        ds = MultiTaskDataset(str(data_path), config=config, tokenizer=tokenizer)
        sample = ds[0]
        print(f"  ✅ Dataset size  : {len(ds)}")
        print(f"  ✅ Sample keys   : {list(sample.keys())}")
    else:
        print(f"  ⚠️  Data file not found at {data_path}")

    # ── 5. Decode a prediction ───────────────────
    print("\n[5/5] Decoding predictions...")
    for task in CLASSIFICATION_TASKS:
        logits = outputs[task][0]
        pred_idx = logits.argmax().item()
        pred_label = LABEL_MAPS[task][pred_idx]
        print(f"  {task:25s} → {pred_label}")
    risk = outputs["risk_score"][0].item()
    print(f"  {'risk_score':25s} → {risk:.4f}")

    print("\n" + "=" * 60)
    print("  ✅ All checks passed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
