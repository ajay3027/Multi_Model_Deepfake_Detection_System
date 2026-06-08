"""Text processing utilities for document analysis."""

import re
from typing import List, Tuple
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

class TextProcessor:
    """Process and prepare text for analysis."""
    
    def __init__(self):
        """Initialize text processor."""
        try:
            self.stop_words = set(stopwords.words('english'))
        except:
            self.stop_words = set()
    
    def clean_text(self, text: str) -> str:
        """Clean text by removing extra whitespace."""
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        return text
    
    def get_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        try:
            sentences = sent_tokenize(text)
        except:
            sentences = [s.strip() for s in text.split('.') if s.strip()]
        return sentences
    
    def get_tokens(self, text: str, lowercase: bool = True) -> List[str]:
        """Tokenize text into words."""
        try:
            tokens = word_tokenize(text)
        except:
            tokens = text.split()
        
        if lowercase:
            tokens = [t.lower() for t in tokens]
        return tokens
    
    def chunk_text(self, text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks."""
        tokens = self.get_tokens(text)
        chunks = []
        stride = chunk_size - overlap
        
        for i in range(0, len(tokens), stride):
            chunk_tokens = tokens[i:i + chunk_size]
            chunk = ' '.join(chunk_tokens)
            chunks.append(chunk)
            if i + chunk_size >= len(tokens):
                break
        
        return chunks if chunks else [text]
    
    def get_word_frequencies(self, text: str) -> dict:
        """Calculate word frequency distribution."""
        tokens = self.get_tokens(text, lowercase=True)
        tokens = [t for t in tokens if t.isalnum() and t not in self.stop_words]
        
        freq = {}
        for token in tokens:
            freq[token] = freq.get(token, 0) + 1
        return freq
