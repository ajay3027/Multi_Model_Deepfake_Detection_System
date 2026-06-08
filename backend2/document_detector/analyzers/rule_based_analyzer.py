"""Rule-based forensic analyzer for text patterns."""

import re
import math
from typing import Dict, List
from collections import Counter
import numpy as np
from ..utils.text_processor import TextProcessor

class RuleBasedAnalyzer:
    """Analyze text using rule-based forensic techniques."""
    
    def __init__(self):
        """Initialize the analyzer."""
        self.processor = TextProcessor()
        self.suspicious_phrases = {
            "in conclusion": 1.0, "furthermore": 0.8, "it is important to note": 1.0,
            "plays a significant role": 0.9, "in today's world": 0.7, "one of the most": 0.8,
            "in the modern era": 0.7, "according to": 0.6, "in the context of": 0.7,
            "ultimately": 0.6, "by and large": 0.8, "for the purposes of": 0.7,
            "the fact that": 0.6, "it can be argued": 0.8, "this demonstrates": 0.7,
            "as previously mentioned": 0.9, "in addition": 0.5, "moreover": 0.5,
            "to put it differently": 0.7, "as one can see": 0.8,
        }
    
    def analyze(self, text: str) -> Dict[str, float]:
        """Perform comprehensive rule-based analysis."""
        sentences = self.processor.get_sentences(text)
        tokens = self.processor.get_tokens(text)
        
        results = {
            "repetition_score": self._analyze_repetition(text),
            "sentence_uniformity_score": self._analyze_sentence_uniformity(sentences),
            "vocabulary_diversity_score": self._analyze_vocabulary_diversity(tokens),
            "suspicious_phrase_score": self._analyze_suspicious_phrases(text),
            "punctuation_rhythm_score": self._analyze_punctuation_rhythm(sentences),
            "sentence_length_variance": self._analyze_sentence_length_variance(sentences),
            "entropy_score": self._analyze_entropy(tokens),
        }
        
        results["composite_rule_score"] = self._combine_scores(results)
        return results
    
    def _analyze_repetition(self, text: str) -> float:
        """Detect word and phrase repetition (AI-generated text repeats more)."""
        sentences = self.processor.get_sentences(text)
        if len(sentences) < 2:
            return 0.0
        
        text_lower = text.lower()
        words = self.processor.get_tokens(text_lower)
        
        bigrams = [(words[i], words[i + 1]) for i in range(len(words) - 1)]
        if not bigrams:
            return 0.0
        
        bigram_counts = Counter(bigrams)
        total_bigrams = len(bigrams)
        repeated_bigrams = sum(1 for count in bigram_counts.values() if count > 1)
        
        repetition = repeated_bigrams / total_bigrams
        return min(repetition * 2, 1.0)
    
    def _analyze_sentence_uniformity(self, sentences: List[str]) -> float:
        """Check if sentences have uniform structure."""
        if len(sentences) < 3:
            return 0.0
        
        lengths = [len(s.split()) for s in sentences]
        mean_length = np.mean(lengths)
        std_length = np.std(lengths)
        
        if mean_length == 0:
            return 0.0
        
        cv = std_length / mean_length
        return max(0, 1 - cv)
    
    def _analyze_vocabulary_diversity(self, tokens: List[str]) -> float:
        """Check vocabulary diversity."""
        if len(tokens) < 10:
            return 1.0
        
        unique_tokens = len(set(t.lower() for t in tokens))
        total_tokens = len(tokens)
        diversity = unique_tokens / total_tokens
        
        return 1.0 - diversity
    
    def _analyze_suspicious_phrases(self, text: str) -> float:
        """Detect common AI phrases."""
        text_lower = text.lower()
        total_score = 0.0
        
        for phrase, weight in self.suspicious_phrases.items():
            count = text_lower.count(phrase)
            total_score += count * weight
        
        sentences = self.processor.get_sentences(text)
        num_sentences = max(len(sentences), 1)
        
        normalized_score = total_score / (num_sentences * 0.1)
        return min(normalized_score, 1.0)
    
    def _analyze_punctuation_rhythm(self, sentences: List[str]) -> float:
        """Analyze punctuation patterns."""
        if len(sentences) < 3:
            return 0.0
        
        punct_counts = []
        for sent in sentences:
            punct_count = sum(1 for c in sent if c in '.,!?;:-')
            punct_counts.append(punct_count)
        
        if not punct_counts:
            return 0.0
        
        mean_punct = np.mean(punct_counts)
        std_punct = np.std(punct_counts)
        
        if mean_punct == 0:
            return 0.0
        
        cv = std_punct / mean_punct
        return max(0, 1 - cv)
    
    def _analyze_sentence_length_variance(self, sentences: List[str]) -> float:
        """Higher variance = more human-like."""
        if len(sentences) < 3:
            return 1.0
        
        lengths = [len(s.split()) for s in sentences]
        mean_length = np.mean(lengths)
        std_length = np.std(lengths)
        
        if mean_length == 0:
            return 0.0
        
        cv = std_length / mean_length
        return min(cv, 1.0)
    
    def _analyze_entropy(self, tokens: List[str]) -> float:
        """Calculate Shannon entropy of token distribution."""
        if len(tokens) < 10:
            return 1.0
        
        token_counts = Counter(t.lower() for t in tokens)
        total = len(tokens)
        
        entropy = 0
        for count in token_counts.values():
            p = count / total
            if p > 0:
                entropy -= p * math.log2(p)
        
        max_entropy = math.log2(total)
        if max_entropy == 0:
            return 0.5
        
        normalized_entropy = entropy / max_entropy
        return normalized_entropy
    
    def _combine_scores(self, scores: Dict[str, float]) -> float:
        """Combine individual scores into composite rule-based score."""
        ai_indicators = [
            scores.get("repetition_score", 0.0),
            scores.get("sentence_uniformity_score", 0.0),
            scores.get("vocabulary_diversity_score", 0.0),
            scores.get("suspicious_phrase_score", 0.0),
            scores.get("punctuation_rhythm_score", 0.0),
        ]
        
        human_indicators = [
            scores.get("sentence_length_variance", 0.0),
            scores.get("entropy_score", 0.0),
        ]
        
        ai_score = np.mean(ai_indicators) if ai_indicators else 0.5
        human_score = np.mean(human_indicators) if human_indicators else 0.5
        
        composite = (ai_score * 0.6) + ((1.0 - human_score) * 0.4)
        return min(max(composite, 0.0), 1.0)
