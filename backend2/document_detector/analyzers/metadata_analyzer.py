"""Metadata analysis for documents."""

from typing import Dict, Optional

class MetadataAnalyzer:
    """Analyze document metadata."""
    
    def analyze(self, file_type: str, metadata: Optional[Dict]) -> Dict[str, float]:
        """Analyze document metadata."""
        if file_type == 'pdf' and metadata:
            return self._analyze_pdf_metadata(metadata)
        
        return {"metadata_score": 0.5, "has_metadata": False}
    
    def _analyze_pdf_metadata(self, metadata: Dict) -> Dict[str, float]:
        """Analyze PDF metadata."""
        score = 0.5
        details = {}
        
        if metadata.get("author"):
            score -= 0.1
            details["has_author"] = True
        else:
            score += 0.15
            details["has_author"] = False
        
        if metadata.get("producer"):
            producer = str(metadata.get("producer", "")).lower()
            suspicious_producers = ["python", "pyfpdf", "reportlab", "automated", "generated", "script"]
            
            if any(sp in producer for sp in suspicious_producers):
                score += 0.2
                details["suspicious_producer"] = True
            else:
                score -= 0.1
                details["suspicious_producer"] = False
        else:
            score += 0.1
            details["has_producer"] = False
        
        has_creation = metadata.get("creation_date") is not None
        has_modification = metadata.get("modification_date") is not None
        
        if not has_creation and not has_modification:
            score += 0.1
            details["has_dates"] = False
        else:
            score -= 0.1
            details["has_dates"] = True
        
        num_pages = metadata.get("num_pages", 1)
        details["num_pages"] = num_pages
        
        if num_pages < 1:
            score += 0.1
            details["short_document"] = True
        
        score = max(0.0, min(1.0, score))
        details["metadata_score"] = score
        details["has_metadata"] = True
        
        return details
