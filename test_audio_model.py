#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(__file__))

from backend2.custom_audio_model import AudioDetectionModel

def test_model_loading():
    try:
        model = AudioDetectionModel('backend2/models/audio_detection_model.pth')
        print('✓ Audio model loaded successfully')
        return True
    except Exception as e:
        print(f'✗ Failed to load audio model: {e}')
        return False

if __name__ == '__main__':
    test_model_loading()