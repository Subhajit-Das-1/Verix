import csv
import random
import torch
from torch.utils.data import Dataset
from pathlib import Path

class HateSpeechDataset(Dataset):
    """
    Reads data.csv and provides input_ids, attention_mask, and labels
    specifically for binary classification (Hate Speech vs Non-Hate).
    """
    def __init__(self, csv_path: str, tokenizer, max_length: int = 128, max_samples: int = 5000):
        self.texts = []
        self.labels = []
        self.tokenizer = tokenizer
        self.max_length = max_length

        path = Path(csv_path)
        if not path.exists():
            raise FileNotFoundError(f"Dataset not found at: {path.absolute()}")

        raw_data = []
        with open(path, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    text_val = row["text"].strip()
                    hate_val = int(row["hate_label"])
                    if text_val:
                        raw_data.append((text_val, hate_val))
                except (ValueError, KeyError):
                    continue
        
        # Shuffle and sample to save training time
        random.seed(42)  # For reproducibility
        random.shuffle(raw_data)
        if max_samples and max_samples < len(raw_data):
            raw_data = raw_data[:max_samples]
            
        print(f"Loaded {len(raw_data)} samples for Hate Speech Training from {path.name}")
        
        for text_val, hate_val in raw_data:
            self.texts.append(text_val)
            # Binary classification expects the label target simply as "labels"
            self.labels.append(hate_val)

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        text = self.texts[idx]
        
        # Tokenize directly to tensors
        encoding = self.tokenizer(
            text,
            max_length=self.max_length,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )
        
        return {
            "input_ids": encoding["input_ids"].squeeze(0),
            "attention_mask": encoding["attention_mask"].squeeze(0),
            "labels": torch.tensor(self.labels[idx], dtype=torch.long)
        }
