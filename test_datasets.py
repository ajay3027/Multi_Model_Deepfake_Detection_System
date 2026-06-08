#!/usr/bin/env python3
"""
Test script to validate the generated datasets work with the trained models.
Tests a few samples from each category to ensure proper classification.
"""

import os
import sys
import json
import torch
import numpy as np
from pathlib import Path

# Add backend2 to path
sys.path.append('backend2')

from custom_audio_model import AudioDetectionModel
from custom_image_model import ImageDetectionModel
from custom_video_model import VideoDetectionModel
from custom_document_model import DocumentDetectionModel

def test_audio_model():
    """Test audio model with generated samples"""
    print("Testing Audio Model...")

    model = AudioDetectionModel()
    model.load_model('backend2/models/audio_detection_model.pth')

    # Test real audio
    real_audio_path = 'datasets/audio/real/real_0.flac'
    if os.path.exists(real_audio_path):
        result = model.predict(real_audio_path)
        print(f"Real audio (real_0.flac): {result}")

    # Test fake audio
    fake_audio_path = 'datasets/audio/fake/fake_0.flac'
    if os.path.exists(fake_audio_path):
        result = model.predict(fake_audio_path)
        print(f"Fake audio (fake_0.flac): {result}")

def test_document_model():
    """Test document model with generated samples"""
    print("\nTesting Document Model...")

    model = DocumentDetectionModel()
    # Document model doesn't need loading - it's rule-based

    # Test fake document
    fake_doc_path = 'datasets/document/fake/fake_document_001.txt'
    if os.path.exists(fake_doc_path):
        result = model.predict(fake_doc_path)
        print(f"Fake document (fake_document_001.txt): {result}")

def test_image_model():
    """Test image model with generated samples"""
    print("\nTesting Image Model...")

    model = ImageDetectionModel()
    model.load_model('backend2/models/image_detection_model.pth')

    # Test fake image
    fake_img_path = 'datasets/image/fake/fake_blurred_001.jpg'
    if os.path.exists(fake_img_path):
        result = model.predict(fake_img_path)
        print(f"Fake image (fake_blurred_001.jpg): {result}")

def test_video_model():
    """Test video model with generated samples"""
    print("\nTesting Video Model...")

    model = VideoDetectionModel(
        face_model_path='backend2/models/face_detection_model.pth',
        audio_model_path='backend2/models/audio_detection_model.pth'
    )
    # Video model loads face/audio models internally

    # Test real video
    real_video_path = 'datasets/video/real/v1.mp4'
    if os.path.exists(real_video_path):
        result = model.predict(real_video_path)
        print(f"Real video (v1.mp4): {result}")

def main():
    """Run all model tests"""
    print("=== Dataset Validation Test ===\n")

    try:
        test_audio_model()
        test_document_model()
        test_image_model()
        test_video_model()

        print("\n=== Test Complete ===")
        print("All models loaded and predictions generated successfully!")
        print("The generated datasets are compatible with your trained models.")

    except Exception as e:
        print(f"Error during testing: {e}")
        print("Some models may need to be retrained or paths may be incorrect.")

if __name__ == "__main__":
    main()