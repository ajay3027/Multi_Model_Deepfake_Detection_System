"""Transformer-based AI text detection using pretrained models."""

from typing import Dict
import torch
import numpy as np

try:
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

from ..utils.text_processor import TextProcessor
from ..utils.logger import get_logger

logger = get_logger(__name__)

class TransformerAnalyzer:
    """Analyze text using pretrained transformer models."""
    
    def __init__(self, model_name: str = "roberta-base-openai-detector", device: str = "cpu"):
        """Initialize transformer analyzer."""
        self.device = device if torch.cuda.is_available() else "cpu"
        self.processor = TextProcessor()
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        
        if TRANSFORMERS_AVAILABLE:
            try:
                logger.info(f"Loading transformer model: {model_name}")
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
                self.model.to(self.device)
                self.model.eval()
                logger.info(f"Model loaded on {self.device}")
            except Exception as e:
                logger.warning(f"Failed to load {model_name}: {str(e)}")
    
    def is_available(self) -> bool:
        """Check if model is available."""
        return self.model is not None and self.tokenizer is not None
    
    def analyze(self, text: str, chunk_size: int = 512) -> Dict[str, float]:
        """Analyze text using transformer model."""
        if not self.is_available():
            logger.warning("Transformer model not available")
            return {"transformer_score": 0.5, "available": False}
        
        try:
            chunks = self.processor.chunk_text(text, chunk_size=chunk_size)
            if not chunks:
                chunks = [text]
            
            scores = []
            for chunk in chunks:
                chunk_score = self._predict_chunk(chunk)
                scores.append(chunk_score)
            
            mean_score = np.mean(scores) if scores else 0.5
            
            return {
                "transformer_score": float(mean_score),
                "num_chunks": len(chunks),
                "available": True
            }
        except Exception as e:
            logger.error(f"Error in transformer analysis: {str(e)}")
            return {"transformer_score": 0.5, "available": False}
    
    def _predict_chunk(self, text: str) -> float:
        """Get prediction for a single text chunk."""
        try:
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probs = torch.softmax(logits, dim=1)
                ai_prob = probs[0, 1].item()
            
            return ai_prob
        except Exception as e:
            logger.warning(f"Error in chunk prediction: {str(e)}")
            return 0.5
