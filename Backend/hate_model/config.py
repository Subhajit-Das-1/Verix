import os
from dataclasses import dataclass

@dataclass
class HateModelConfig:
    # Selected a small, fast multi-lingual model for Indian languages
    model_name: str = "distilbert-base-multilingual-cased"
    
    # Path to dataset
    data_path: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data.csv")
    
    # Text config
    max_length: int = 128
    
    # Labels
    num_labels: int = 2
    id2label = {0: "Non-Hate", 1: "Hate Speech"}
    label2id = {"Non-Hate": 0, "Hate Speech": 1}
    
    # Subset settings for faster hackathon training
    max_samples: int = 5000
    
    # Training Hyperparameters optimized for CPU/Memory speed
    batch_size: int = 8
    epochs: int = 2
    learning_rate: float = 2e-5
    warmup_steps: int = 50
    weight_decay: float = 0.01
    
    # Output
    output_dir: str = os.path.join(os.path.dirname(__file__), "outputs")
    checkpoint_dir: str = os.path.join(os.path.dirname(__file__), "checkpoints")
