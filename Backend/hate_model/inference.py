import torch
import os
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from .config import HateModelConfig

class HatePredictor:
    """Inference wrapper for the newly trained Hate Speech binary classifier."""
    def __init__(self, checkpoint_path=None):
        if checkpoint_path is None:
            checkpoint_path = os.path.join(os.path.dirname(__file__), "checkpoints", "best_model")
            
        self.device = torch.device(
            "cuda" if torch.cuda.is_available() 
            else "mps" if torch.backends.mps.is_available() 
            else "cpu"
        )
        
        self.tokenizer = AutoTokenizer.from_pretrained(checkpoint_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(checkpoint_path)
        self.model.to(self.device)
        self.model.eval()
        
    @torch.no_grad()
    def predict(self, text: str) -> bool:
        """Returns True if hate speech, False otherwise."""
        inputs = self.tokenizer(
            text, 
            return_tensors="pt", 
            truncation=True, 
            padding="max_length", 
            max_length=128
        ).to(self.device)
        
        outputs = self.model(**inputs)
        probs = torch.softmax(outputs.logits, dim=-1)
        pred_idx = probs.argmax().item()
        
        # label2id in config maps {"Non-Hate": 0, "Hate Speech": 1}
        return bool(pred_idx == 1)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", type=str, required=True)
    args = parser.parse_args()
    
    predictor = HatePredictor()
    is_hate = predictor.predict(args.text)
    print(f"Text: {args.text}\nHate Speech: {is_hate}")
