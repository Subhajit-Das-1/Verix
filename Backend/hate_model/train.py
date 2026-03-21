import os
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments
)
from .config import HateModelConfig
from .dataset import HateSpeechDataset

def main():
    config = HateModelConfig()
    
    # 1. Ensure Directories exist
    os.makedirs(config.output_dir, exist_ok=True)
    os.makedirs(config.checkpoint_dir, exist_ok=True)
    
    print("========================================")
    print("       Hate Speech Fine-Tuning          ")
    print("========================================")
    print(f"Model  : {config.model_name}")
    print(f"Subset : {config.max_samples} Samples max")
    print(f"Epochs : {config.epochs}")
    print("========================================")

    # 2. Tokenizer & Dataset
    print("Loading Tokenizer and parsing data.csv...")
    tokenizer = AutoTokenizer.from_pretrained(config.model_name)
    dataset = HateSpeechDataset(config.data_path, tokenizer, max_length=config.max_length, max_samples=config.max_samples)
    
    # Train/Validation Split (90/10)
    train_size = int(0.9 * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])

    # 3. Model Definition
    # We use AutoModelForSequenceClassification natively since this is just 1 binary target!
    print("Initializing DistilBERT Sequence Classifier...")
    model = AutoModelForSequenceClassification.from_pretrained(
        config.model_name,
        num_labels=config.num_labels,
        id2label=config.id2label,
        label2id=config.label2id
    )

    # 4. Trainer
    training_args = TrainingArguments(
        output_dir=config.output_dir,
        num_train_epochs=config.epochs,
        per_device_train_batch_size=config.batch_size,
        per_device_eval_batch_size=config.batch_size,
        eval_strategy="epoch",
        save_strategy="epoch",
        learning_rate=config.learning_rate,
        weight_decay=config.weight_decay,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss"
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
    )

    # 5. Train
    print("Beginning Training...")
    trainer.train()

    # 6. Save
    best_path = os.path.join(config.checkpoint_dir, "best_model")
    print(f"Saving finalized best model to {best_path}...")
    model.save_pretrained(best_path)
    tokenizer.save_pretrained(best_path)
    print("✅ Completed Hate Speech Pipeline Training.")

if __name__ == "__main__":
    main()
