from .config import ModelConfig, LABEL_MAPS
from .model import MultiTaskModel
from .dataset import MultiTaskDataset
from .inference import MultiTaskPredictor

__all__ = [
    "ModelConfig",
    "LABEL_MAPS",
    "MultiTaskModel",
    "MultiTaskDataset",
    "MultiTaskPredictor",
]
