
"""
Hybrid Forensic Document Detection Model
Professional-grade AI-text detection using pretrained transformer models.
"""

from pathlib import Path


class DocumentDetectionModel:
    """
    Professional document authenticity detector using hybrid approach.
    
    Combines:
    - Transformer models (RoBERTa fine-tuned for AI detection)
    - Perplexity analysis (GPT-2 language model)
    - Rule-based forensic analysis
    - Metadata analysis
    
    More accurate than rule-based approach for modern AI-generated text.
    """
    
    def __init__(self):
        """Initialize the hybrid document detector."""
        self.name = "HybridDocumentDetectionModel"
        self.detector = None
        self._detector = None
        self._logger = None
        self._initialize()
    
    def _initialize(self):
        """Initialize detector on first use."""
        try:
            from .document_detector.detector import HybridDocumentDetector
            
            # Determine device
            device = self._get_device()
            
            # Initialize detector
            self.detector = HybridDocumentDetector(device=device)
            self._detector = self.detector
            
        except Exception as e:
            print(f"Warning: Could not initialize hybrid detector: {str(e)}")
            self.detector = None
    
    def _get_device(self):
        """Determine if GPU is available."""
        try:
            import sys
            # Dynamically import torch to avoid linter issues
            torch_name = 'torch'
            if torch_name in sys.modules:
                torch = sys.modules[torch_name]
                return "cuda" if torch.cuda.is_available() else "cpu"
        except:
            pass
        return "cpu"
    
    def predict(self, file_path, return_details=True):
        """
        Predict if a document is AI-generated.
        
        Args:
            file_path: Path to TXT or PDF file
            return_details: Include detailed analysis
            
        Returns:
            {
                "label": "AI-Generated" | "Authentic" | "Inconclusive",
                "confidence": 0-1,
                "fake_probability": 0-1,
                "real_probability": 0-1,
                "authentication_score": 0-1,
                "analysis": {...}
            }
        """
        if self.detector is None:
            self._initialize()
        
        try:
            if self.detector is None:
                raise RuntimeError("Detector not initialized")
            
            result = self.detector.predict(file_path, return_details=return_details)
            result["authentication_score"] = result.get("real_probability", 0.5)
            
            return result
        
        except Exception as e:
            return {
                "label": "Error",
                "confidence": 0.0,
                "fake_probability": 0.5,
                "real_probability": 0.5,
                "authentication_score": 0.5,
                "error": str(e)
            }
    
    def analyze_text(self, text, return_details=True):
        """
        Analyze text directly.
        
        Args:
            text: Text to analyze
            return_details: Include detailed breakdown
            
        Returns:
            Analysis result dictionary
        """
        if self.detector is None:
            self._initialize()
        
        try:
            if self.detector is None:
                raise RuntimeError("Detector not initialized")
            
            result = self.detector.analyze_text_directly(text, return_details=return_details)
            result["authentication_score"] = result.get("real_probability", 0.5)
            
            return result
        
        except Exception as e:
            return {
                "label": "Error",
                "confidence": 0.0,
                "fake_probability": 0.5,
                "real_probability": 0.5,
                "authentication_score": 0.5,
                "error": str(e)
            }


if __name__ == "__main__":
    model = DocumentDetectionModel()
    print("Hybrid Document Detection Model Ready")

