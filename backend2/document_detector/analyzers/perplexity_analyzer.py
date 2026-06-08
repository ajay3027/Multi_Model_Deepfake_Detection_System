"""Perplexity-based analysis for AI text detection."""

from typing import Dict
import torch
import numpy as np

try:
    from transformers import GPT2Tokenizer, GPT2LMHeadModel
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

from ..utils.text_processor import TextProcessor
from ..utils.logger import get_logger

logger = get_logger(__name__)

class PerplexityAnalyzer:
    """Analyze text perplexity to detect AI-generated content."""
    
    def __init__(self, model_name: str = "distilgpt2", device: str = "cpu"):
        """Initialize perplexity analyzer."""
        self.device = device if torch.cuda.is_available() else "cpu"
        self.processor = TextProcessor()
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        
        if TRANSFORMERS_AVAILABLE:
            try:
                logger.info(f"Loading language model: {model_name}")
                self.tokenizer = GPT2Tokenizer.from_pretrained(model_name)
                self.model = GPT2LMHeadModel.from_pretrained(model_name)
                self.model.to(self.device)
                self.model.eval()
                logger.info("Language model loaded")
            except Exception as e:
                logger.warning(f"Failed to load {model_name}: {str(e)}")
    
    def is_available(self) -> bool:
        """Check if model is available."""
        return self.model is not None and self.tokenizer is not None
    
    def analyze(self, text: str) -> Dict[str, float]:
        """Analyze text perplexity."""
        if not self.is_available():
            return {"perplexity_score": 0.5, "available": False}
        
        try:
            sentences = self.processor.get_sentences(text)
            if not sentences:
                return {"perplexity_score": 0.5, "available": False}
            
            sentence_perplexities = []
            for sent in sentences:
                if len(sent.split()) >= 3:
                    perp = self._calculate_perplexity(sent)
                    if perp is not None:
                        sentence_perplexities.append(perp)
            
            if not sentence_perplexities:
                return {"perplexity_score": 0.5, "available": False}
            
            doc_perplexity = self._calculate_perplexity(text)
            perp_score = self._normalize_perplexity(doc_perplexity)
            
            return {
                "perplexity_score": float(perp_score),
                "document_perplexity": float(doc_perplexity) if doc_perplexity else 0.0,
                "available": True
            }
        except Exception as e:
            logger.error(f"Error in perplexity analysis: {str(e)}")
            return {"perplexity_score": 0.5, "available": False}
    
    def _calculate_perplexity(self, text: str) -> float:
        """Calculate perplexity of text."""
        try:
            encodings = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512
            )
            
            input_ids = encodings["input_ids"].to(self.device)
            if input_ids.shape[1] < 2:
                return None
            
            with torch.no_grad():
                outputs = self.model(input_ids=input_ids, labels=input_ids)
                loss = outputs.loss
            
            if loss is not None:
                perplexity = torch.exp(loss).item()
                return perplexity
            return None
        except Exception as e:
            logger.warning(f"Error calculating perplexity: {str(e)}")
            return None
    
    def _normalize_perplexity(self, perplexity: float) -> float:
        """Normalize perplexity to 0-1 score."""
        if perplexity is None or perplexity <= 0:
            return 0.5
        
        log_perp = np.log(perplexity)
        normalized = 1.0 - ((log_perp - 2.0) / 3.0)
        return max(0.0, min(1.0, normalized))
