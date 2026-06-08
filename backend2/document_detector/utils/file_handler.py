"""File handling utilities for TXT and PDF documents."""

from pathlib import Path
from typing import Optional, Tuple
import PyPDF2

class FileHandler:
    """Handle reading text and PDF files."""
    
    @staticmethod
    def read_text_file(file_path: str) -> str:
        """Read a text file."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        if not path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(path, 'r', encoding='latin-1') as f:
                return f.read()
    
    @staticmethod
    def read_pdf_file(file_path: str) -> Tuple[str, dict]:
        """Read a PDF file and extract metadata."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        text = ""
        metadata = {
            "author": None,
            "creation_date": None,
            "modification_date": None,
            "num_pages": 0,
            "producer": None
        }
        
        try:
            with open(path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                
                if pdf_reader.metadata:
                    metadata["author"] = pdf_reader.metadata.get('/Author')
                    metadata["creation_date"] = pdf_reader.metadata.get('/CreationDate')
                    metadata["modification_date"] = pdf_reader.metadata.get('/ModDate')
                    metadata["producer"] = pdf_reader.metadata.get('/Producer')
                
                metadata["num_pages"] = len(pdf_reader.pages)
                
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise ValueError(f"Error reading PDF: {str(e)}")
        
        return text, metadata
    
    @staticmethod
    def read_file(file_path: str) -> Tuple[str, str, Optional[dict]]:
        """Read a file (TXT or PDF)."""
        path = Path(file_path)
        file_ext = path.suffix.lower()
        
        if file_ext == '.txt':
            text = FileHandler.read_text_file(file_path)
            return text, 'txt', None
        elif file_ext == '.pdf':
            text, metadata = FileHandler.read_pdf_file(file_path)
            return text, 'pdf', metadata
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
