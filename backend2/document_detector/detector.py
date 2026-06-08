"""
Hybrid Forensic Document Detector
Main orchestration module that combines all analyzers for comprehensive AI-text detection.
"""

from typing import Dict, Optional
import numpy as np
from .utils.file_handler import FileHandler
from .utils.text_processor import TextProcessor
from .utils.logger import get_logger
from .analyzers.rule_based_analyzer import RuleBasedAnalyzer
from .analyzers.transformer_analyzer import TransformerAnalyzer
from .analyzers.perplexity_analyzer import PerplexityAnalyzer
from .analyzers.metadata_analyzer import MetadataAnalyzer

logger = get_logger(__name__)

class HybridDocumentDetector:
    """
    Professional-grade hybrid document authenticity detector.
    Combines rule-based, transformer, perplexity, and metadata analysis.
    """
    
    def __init__(self, device: str = "cpu"):
        """
        Initialize the hybrid detector.
        
        Args:
            device: 'cpu' or 'cuda' for model inference
        """
        logger.info("Initializing Hybrid Document Detector...")
        
        self.device = device
        self.file_handler = FileHandler()
        self.text_processor = TextProcessor()
        
        # Initialize analyzers
        self.rule_analyzer = RuleBasedAnalyzer()
        logger.info("✓ Rule-based analyzer initialized")
        
        self.transformer_analyzer = TransformerAnalyzer(device=device)
        if self.transformer_analyzer.is_available():
            logger.info("✓ Transformer analyzer initialized")
        else:
            logger.warning("⚠ Transformer analyzer unavailable (will use fallback)")
        
        self.perplexity_analyzer = PerplexityAnalyzer(device=device)
        if self.perplexity_analyzer.is_available():
            logger.info("✓ Perplexity analyzer initialized")
        else:
            logger.warning("⚠ Perplexity analyzer unavailable (will use fallback)")
        
        self.metadata_analyzer = MetadataAnalyzer()
        logger.info("✓ Metadata analyzer initialized")
        
        logger.info("Hybrid detector ready!")
    
    def predict(self, file_path: str, return_details: bool = True) -> Dict:
        """
        Predict if a document is AI-generated or authentic.
        
        Args:
            file_path: Path to TXT or PDF file
            return_details: Whether to return detailed analysis breakdown
            
        Returns:
            Dictionary with:
            - label: "AI-Generated" or "Authentic"
            - confidence: 0.0-1.0
            - fake_probability: 0.0-1.0
            - real_probability: 0.0-1.0
            - analysis: (optional) detailed scores
        """
        try:
            logger.info(f"Analyzing: {file_path}")
            
            # Load file
            text, file_type, metadata = self.file_handler.read_file(file_path)
            
            if len(text.strip()) < 50:
                logger.warning("Text too short for reliable analysis")
                return {
                    "label": "Inconclusive",
                    "confidence": 0.3,
                    "fake_probability": 0.5,
                    "real_probability": 0.5,
                    "error": "Text too short for analysis"
                }
            
            # Run all analyzers
            rule_scores = self.rule_analyzer.analyze(text)
            transformer_scores = self.transformer_analyzer.analyze(text)
            perplexity_scores = self.perplexity_analyzer.analyze(text)
            metadata_scores = self.metadata_analyzer.analyze(file_type, metadata)
            
            # Ensemble scoring
            final_scores = self._ensemble_scores(
                rule_scores,
                transformer_scores,
                perplexity_scores,
                metadata_scores
            )
            
            # Generate result
            result = self._generate_result(final_scores, return_details)
            
            # Add detailed analysis if requested
            if return_details:
                result["analysis"] = {
                    "rule_based": rule_scores,
                    "transformer": transformer_scores,
                    "perplexity": perplexity_scores,
                    "metadata": metadata_scores,
                    "text_length": len(text),
                    "num_sentences": len(self.text_processor.get_sentences(text)),
                    "num_words": len(self.text_processor.get_tokens(text))
                }
            
            return result
        
        except Exception as e:
            logger.error(f"Error during analysis: {str(e)}")
            return {
                "label": "Error",
                "confidence": 0.0,
                "fake_probability": 0.5,
                "real_probability": 0.5,
                "error": str(e)
            }
    
    def _ensemble_scores(
        self,
        rule_scores: Dict,
        transformer_scores: Dict,
        perplexity_scores: Dict,
        metadata_scores: Dict
    ) -> Dict[str, float]:
        """
        Combine scores from all analyzers using weighted ensemble.
        
        Returns:
            Dictionary with combined scores
        """
        # Extract primary scores
        rule_score = rule_scores.get("composite_rule_score", 0.5)
        
        transformer_score = 0.5
        transformer_weight = 0.0
        if transformer_scores.get("available", False):
            transformer_score = transformer_scores.get("transformer_score", 0.5)
            transformer_weight = 0.35
        
        perplexity_score = 0.5
        perplexity_weight = 0.0
        if perplexity_scores.get("available", False):
            perplexity_score = perplexity_scores.get("perplexity_score", 0.5)
            perplexity_weight = 0.25
        
        metadata_score = metadata_scores.get("metadata_score", 0.5)
        
        # Weights (sum = 1.0)
        rule_weight = 0.25
        metadata_weight = 0.15
        
        # Normalize weights if some analyzers unavailable
        total_weight = rule_weight + transformer_weight + perplexity_weight + metadata_weight
        if total_weight > 0:
            rule_weight = rule_weight / total_weight
            transformer_weight = transformer_weight / total_weight
            perplexity_weight = perplexity_weight / total_weight
            metadata_weight = metadata_weight / total_weight
        
        # Weighted ensemble
        ensemble_score = (
            rule_weight * rule_score +
            transformer_weight * transformer_score +
            perplexity_weight * perplexity_score +
            metadata_weight * metadata_score
        )
        
        # Confidence based on agreement between analyzers
        scores = [rule_score, transformer_score, perplexity_score, metadata_score]
        scores_std = np.std(scores)
        confidence_modifier = 1.0 - (scores_std * 0.5)  # Higher agreement = higher confidence
        
        return {
            "ensemble_score": ensemble_score,
            "confidence_modifier": confidence_modifier,
            "rule_score": rule_score,
            "transformer_score": transformer_score,
            "perplexity_score": perplexity_score,
            "metadata_score": metadata_score
        }
    
    def _generate_result(
        self,
        scores: Dict[str, float],
        return_details: bool
    ) -> Dict:
        """Generate final result dictionary."""
        ai_probability = scores["ensemble_score"]
        
        # Calibrate threshold (0.5 = 50% AI)
        if ai_probability < 0.35:
            label = "Authentic"
        elif ai_probability > 0.65:
            label = "AI-Generated"
        else:
            label = "Inconclusive"
        
        # Confidence calculation
        # Higher confidence when far from 0.5, and when analyzers agree
        distance_from_neutral = abs(ai_probability - 0.5)
        confidence = 0.5 + (distance_from_neutral * 0.9)
        confidence = confidence * scores.get("confidence_modifier", 1.0)
        confidence = min(max(confidence, 0.4), 0.99)
        
        result = {
            "label": label,
            "confidence": float(confidence),
            "fake_probability": float(ai_probability),
            "real_probability": float(1.0 - ai_probability),
        }
        
        return result
    
    def analyze_text_directly(self, text: str, return_details: bool = True) -> Dict:
        """
        Analyze text directly without loading from file.
        
        Args:
            text: Text to analyze
            return_details: Whether to return detailed breakdown
            
        Returns:
            Analysis result dictionary
        """
        try:
            if len(text.strip()) < 50:
                return {
                    "label": "Inconclusive",
                    "confidence": 0.3,
                    "fake_probability": 0.5,
                    "real_probability": 0.5,
                    "error": "Text too short"
                }
            
            # Run analyzers
            rule_scores = self.rule_analyzer.analyze(text)
            transformer_scores = self.transformer_analyzer.analyze(text)
            perplexity_scores = self.perplexity_analyzer.analyze(text)
            
            # Ensemble without metadata
            final_scores = self._ensemble_scores_text(
                rule_scores,
                transformer_scores,
                perplexity_scores
            )
            
            result = self._generate_result(final_scores, return_details)
            
            if return_details:
                result["analysis"] = {
                    "rule_based": rule_scores,
                    "transformer": transformer_scores,
                    "perplexity": perplexity_scores,
                    "text_length": len(text),
                    "num_sentences": len(self.text_processor.get_sentences(text)),
                }
            
            return result
        
        except Exception as e:
            logger.error(f"Error analyzing text: {str(e)}")
            return {
                "label": "Error",
                "confidence": 0.0,
                "fake_probability": 0.5,
                "real_probability": 0.5,
                "error": str(e)
            }
    
    def _ensemble_scores_text(self, rule_scores, transformer_scores, perplexity_scores):
        """Ensemble for text-only analysis (no metadata)."""
        rule_score = rule_scores.get("composite_rule_score", 0.5)
        
        transformer_score = 0.5
        transformer_weight = 0.0
        if transformer_scores.get("available", False):
            transformer_score = transformer_scores.get("transformer_score", 0.5)
            transformer_weight = 0.40
        
        perplexity_score = 0.5
        perplexity_weight = 0.0
        if perplexity_scores.get("available", False):
            perplexity_score = perplexity_scores.get("perplexity_score", 0.5)
            perplexity_weight = 0.30
        
        rule_weight = 0.30
        
        total_weight = rule_weight + transformer_weight + perplexity_weight
        if total_weight > 0:
            rule_weight = rule_weight / total_weight
            transformer_weight = transformer_weight / total_weight
            perplexity_weight = perplexity_weight / total_weight
        
        ensemble_score = (
            rule_weight * rule_score +
            transformer_weight * transformer_score +
            perplexity_weight * perplexity_score
        )
        
        scores = [rule_score, transformer_score, perplexity_score]
        scores_std = np.std(scores)
        confidence_modifier = 1.0 - (scores_std * 0.5)
        
        return {
            "ensemble_score": ensemble_score,
            "confidence_modifier": confidence_modifier,
            "rule_score": rule_score,
            "transformer_score": transformer_score,
            "perplexity_score": perplexity_score,
        }
