#!/usr/bin/env python
"""
Test Script for Hybrid Document Detector
Run this to verify installation and test basic functionality
"""

import sys
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported."""
    print("=" * 60)
    print("TESTING IMPORTS")
    print("=" * 60)
    
    modules = [
        'torch',
        'transformers',
        'nltk',
        'sklearn',
        'numpy',
        'PyPDF2'
    ]
    
    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module}")
        except ImportError as e:
            print(f"✗ {module}: {str(e)}")
            return False
    
    return True


def test_detector_init():
    """Test detector initialization."""
    print("\n" + "=" * 60)
    print("TESTING DETECTOR INITIALIZATION")
    print("=" * 60)
    
    try:
        from backend2.custom_document_model import DocumentDetectionModel
        
        print("Initializing detector (this may take a minute on first run)...")
        model = DocumentDetectionModel()
        print("✓ Detector initialized successfully")
        
        return model
    except Exception as e:
        print(f"✗ Initialization failed: {str(e)}")
        return None


def test_text_analysis(model):
    """Test text analysis."""
    if not model:
        print("Skipping text analysis (no model)")
        return False
    
    print("\n" + "=" * 60)
    print("TESTING TEXT ANALYSIS")
    print("=" * 60)
    
    # Test with AI-generated style text
    ai_text = """
    In conclusion, artificial intelligence represents a transformative technology that 
    has become increasingly prevalent in modern society. Furthermore, it is important to 
    note that the applications of this powerful tool are expanding at an unprecedented rate. 
    The significance of AI in today's world cannot be overstated, and one of the most 
    important considerations is how we implement this technology responsibly.
    """
    
    # Test with human-written style text
    human_text = """
    I was walking home yesterday when I saw something strange. The old oak tree 
    near my street was split in two - must have been struck by lightning during 
    that storm last week. I've lived here for ten years and never seen anything 
    like it. Pretty crazy how nature works sometimes, right? Anyway, the city 
    is probably going to remove it soon.
    """
    
    try:
        print("\nAnalyzing AI-style text...")
        result_ai = model.analyze_text(ai_text, return_details=False)
        print(f"  Label: {result_ai['label']}")
        print(f"  AI Probability: {result_ai['fake_probability']:.1%}")
        print(f"  Confidence: {result_ai['confidence']:.1%}")
        
        print("\nAnalyzing human-style text...")
        result_human = model.analyze_text(human_text, return_details=False)
        print(f"  Label: {result_human['label']}")
        print(f"  AI Probability: {result_human['fake_probability']:.1%}")
        print(f"  Confidence: {result_human['confidence']:.1%}")
        
        print("\n✓ Text analysis working correctly")
        return True
    
    except Exception as e:
        print(f"✗ Text analysis failed: {str(e)}")
        return False


def test_file_analysis(model):
    """Test file analysis."""
    if not model:
        print("Skipping file analysis (no model)")
        return False
    
    print("\n" + "=" * 60)
    print("TESTING FILE ANALYSIS")
    print("=" * 60)
    
    try:
        # Create test file
        import tempfile
        test_text = """
        This is a test document for the detector. It contains some content
        that will be analyzed to determine if it was AI-generated or not.
        The detector uses multiple techniques to make this determination.
        """
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(test_text)
            temp_path = f.name
        
        print(f"\nAnalyzing test file: {temp_path}")
        result = model.predict(temp_path, return_details=False)
        print(f"  Label: {result['label']}")
        print(f"  AI Probability: {result['fake_probability']:.1%}")
        print(f"  Confidence: {result['confidence']:.1%}")
        
        # Clean up
        import os
        os.remove(temp_path)
        
        print("\n✓ File analysis working correctly")
        return True
    
    except Exception as e:
        print(f"✗ File analysis failed: {str(e)}")
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("HYBRID DOCUMENT DETECTOR - TEST SUITE")
    print("=" * 60)
    
    # Test imports
    if not test_imports():
        print("\n✗ Import test failed. Please install dependencies:")
        print("  pip install -r backend2/document_detector/requirements.txt")
        return 1
    
    # Test detector initialization
    model = test_detector_init()
    if not model:
        print("\n✗ Initialization failed. Check internet connection for model downloads.")
        return 1
    
    # Test analyses
    text_ok = test_text_analysis(model)
    file_ok = test_file_analysis(model)
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Imports:          ✓")
    print(f"Initialization:   ✓")
    print(f"Text Analysis:    {'✓' if text_ok else '✗'}")
    print(f"File Analysis:    {'✓' if file_ok else '✗'}")
    print("=" * 60)
    
    if text_ok and file_ok:
        print("\n✓ All tests passed! System is ready.")
        return 0
    else:
        print("\n✗ Some tests failed. Check errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
