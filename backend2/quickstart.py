"""
Quick Start Guide for Backend2
This script helps you get started with training and using custom models
"""

import os
import sys
from pathlib import Path
import torch
import shutil

# Add backend2 to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def setup_directories():
    """Create necessary directories"""
    print("Setting up directories...")
    
    dirs_to_create = [
        'models',
        'datasets/face/real',
        'datasets/face/fake',
        'datasets/audio/real',
        'datasets/audio/fake',
        'datasets/image/real',
        'datasets/image/fake',
        'logs',
        'uploads'
    ]
    
    for dir_path in dirs_to_create:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created {dir_path}")
    
    print("\nDirectory structure created successfully!\n")


def check_dependencies():
    """Check if all dependencies are installed"""
    print("Checking dependencies...")
    
    dependencies = {
        'torch': 'PyTorch',
        'torchvision': 'TorchVision',
        'flask': 'Flask',
        'cv2': 'OpenCV',
        'numpy': 'NumPy',
        'librosa': 'Librosa',
        'PIL': 'Pillow',
    }
    
    all_ok = True
    for module, name in dependencies.items():
        try:
            __import__(module)
            print(f"✓ {name}")
        except ImportError:
            print(f"✗ {name} - NOT INSTALLED")
            all_ok = False
    
    if all_ok:
        print("\nAll dependencies are installed!\n")
    else:
        print("\n⚠ Some dependencies are missing. Run:")
        print("pip install -r requirements.txt\n")
    
    return all_ok


def check_gpu():
    """Check GPU availability"""
    print("Checking GPU availability...")
    
    if torch.cuda.is_available():
        print(f"✓ GPU Available: {torch.cuda.get_device_name(0)}")
        print(f"  CUDA Version: {torch.version.cuda}")
        print(f"  GPUs: {torch.cuda.device_count()}")
    else:
        print("✗ No GPU available - will use CPU (slower)")
    
    print()


def create_sample_data():
    """Create sample data for testing"""
    print("Creating sample data for testing...")
    
    # Create dummy images
    import numpy as np
    from PIL import Image
    
    # Create sample face images
    face_dirs = [
        'datasets/face/real',
        'datasets/face/fake'
    ]
    
    for dir_path in face_dirs:
        for i in range(5):  # 5 sample images per category
            # Create random RGB image
            img_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
            img = Image.fromarray(img_array)
            img.save(f"{dir_path}/sample_{i}.jpg")
    
    print("✓ Created sample face images")
    
    # Create sample audio files
    audio_dirs = [
        'datasets/audio/real',
        'datasets/audio/fake'
    ]
    
    try:
        import soundfile as sf
        
        for dir_path in audio_dirs:
            for i in range(3):  # 3 sample audios per category
                # Create random audio (1 second at 16kHz)
                audio = np.random.normal(0, 0.1, 16000).astype(np.float32)
                sf.write(f"{dir_path}/sample_{i}.wav", audio, 16000)
        
        print("✓ Created sample audio files")
    except:
        print("⚠ Could not create sample audio (install soundfile)")
    
    print()


def show_dataset_structure():
    """Show expected dataset structure"""
    print("=" * 60)
    print("EXPECTED DATASET STRUCTURE")
    print("=" * 60)
    
    structure = """
datasets/
├── face/
│   ├── real/
│   │   ├── image1.jpg
│   │   ├── image2.jpg
│   │   └── ...
│   └── fake/
│       ├── image1.jpg
│       ├── image2.jpg
│       └── ...
│
├── audio/
│   ├── real/
│   │   ├── audio1.wav
│   │   ├── audio2.wav
│   │   └── ...
│   └── fake/
│       ├── audio1.wav
│       ├── audio2.wav
│       └── ...
│
└── image/ (optional)
    ├── real/
    └── fake/
    """
    
    print(structure)
    print("\nTips:")
    print("- Ensure balanced dataset (50% real, 50% fake)")
    print("- Use at least 500-1000 samples for each category")
    print("- For best results, use 5000+ samples per category")
    print("- Ensure image quality and proper face alignment\n")


def train_models_interactive():
    """Interactive model training"""
    print("=" * 60)
    print("INTERACTIVE MODEL TRAINING")
    print("=" * 60)
    print("\nAvailable models to train:")
    print("1. Face Detection Model")
    print("2. Audio Detection Model")
    print("3. Image Detection Model")
    print("0. Exit\n")
    
    choice = input("Select model to train (0-3): ").strip()
    
    if choice == '1':
        train_face_model_interactive()
    elif choice == '2':
        train_audio_model_interactive()
    elif choice == '3':
        train_image_model_interactive()
    elif choice == '0':
        print("Exiting...")
        return
    else:
        print("Invalid choice")


def train_face_model_interactive():
    """Train face model with user input"""
    try:
        from backend2.training import train_face_model
        
        data_dir = input("Data directory [datasets/face]: ").strip() or "datasets/face"
        epochs = int(input("Number of epochs [50]: ").strip() or "50")
        batch_size = int(input("Batch size [32]: ").strip() or "32")
        
        if not Path(data_dir).exists():
            print(f"❌ Directory not found: {data_dir}")
            return
        
        real_count = len(list(Path(data_dir, 'real').glob('*')))
        fake_count = len(list(Path(data_dir, 'fake').glob('*')))
        
        print(f"\nDataset statistics:")
        print(f"  Real images: {real_count}")
        print(f"  Fake images: {fake_count}")
        print(f"  Epochs: {epochs}")
        print(f"  Batch size: {batch_size}")
        
        confirm = input("\nStart training? (y/n): ").strip().lower()
        if confirm != 'y':
            return
        
        print("\nTraining face model...")
        history = train_face_model(
            data_dir=data_dir,
            output_path='models/face_detection_model.pth',
            batch_size=batch_size,
            epochs=epochs,
            val_split=0.2
        )
        
        print("✓ Training complete!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def train_audio_model_interactive():
    """Train audio model with user input"""
    try:
        from backend2.training import train_audio_model
        
        data_dir = input("Data directory [datasets/audio]: ").strip() or "datasets/audio"
        epochs = int(input("Number of epochs [50]: ").strip() or "50")
        batch_size = int(input("Batch size [32]: ").strip() or "32")
        
        if not Path(data_dir).exists():
            print(f"❌ Directory not found: {data_dir}")
            return
        
        real_count = len(list(Path(data_dir, 'real').glob('*')))
        fake_count = len(list(Path(data_dir, 'fake').glob('*')))
        
        print(f"\nDataset statistics:")
        print(f"  Real audios: {real_count}")
        print(f"  Fake audios: {fake_count}")
        print(f"  Epochs: {epochs}")
        print(f"  Batch size: {batch_size}")
        
        confirm = input("\nStart training? (y/n): ").strip().lower()
        if confirm != 'y':
            return
        
        print("\nTraining audio model...")
        history = train_audio_model(
            data_dir=data_dir,
            output_path='models/audio_detection_model.pth',
            batch_size=batch_size,
            epochs=epochs,
            val_split=0.2
        )
        
        print("✓ Training complete!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def train_image_model_interactive():
    """Train image model with user input"""
    try:
        from backend2.training import train_image_model
        
        data_dir = input("Data directory [datasets/image]: ").strip() or "datasets/image"
        epochs = int(input("Number of epochs [50]: ").strip() or "50")
        batch_size = int(input("Batch size [32]: ").strip() or "32")
        
        if not Path(data_dir).exists():
            print(f"❌ Directory not found: {data_dir}")
            return
        
        real_count = len(list(Path(data_dir, 'real').glob('*')))
        fake_count = len(list(Path(data_dir, 'fake').glob('*')))
        
        print(f"\nDataset statistics:")
        print(f"  Real images: {real_count}")
        print(f"  Fake images: {fake_count}")
        print(f"  Epochs: {epochs}")
        print(f"  Batch size: {batch_size}")
        
        confirm = input("\nStart training? (y/n): ").strip().lower()
        if confirm != 'y':
            return
        
        print("\nTraining image model...")
        history = train_image_model(
            data_dir=data_dir,
            output_path='models/image_detection_model.pth',
            batch_size=batch_size,
            epochs=epochs,
            val_split=0.2
        )
        
        print("✓ Training complete!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def start_server():
    """Start Flask server"""
    print("\nStarting Backend2 server...")
    print("Server will run on http://localhost:5001")
    print("Press Ctrl+C to stop\n")
    
    try:
        from main import app
        app.run(host='0.0.0.0', port=5001, debug=True)
    except Exception as e:
        print(f"❌ Error starting server: {str(e)}")


def main():
    """Main setup wizard"""
    print("\n" + "=" * 60)
    print("BACKEND2 - CUSTOM TRAINED MODELS")
    print("Quick Start Setup Wizard")
    print("=" * 60 + "\n")
    
    while True:
        print("What would you like to do?\n")
        print("1. ✓ Initial Setup (directories + dependencies)")
        print("2. 📊 Check GPU and Dependencies")
        print("3. 📁 Create Sample Data")
        print("4. 📚 Show Dataset Structure")
        print("5. 🔧 Train Models (Interactive)")
        print("6. 🚀 Start Backend2 Server")
        print("0. ❌ Exit\n")
        
        choice = input("Select option (0-6): ").strip()
        
        if choice == '1':
            setup_directories()
            check_dependencies()
            check_gpu()
            input("Press Enter to continue...")
            
        elif choice == '2':
            check_dependencies()
            check_gpu()
            input("Press Enter to continue...")
            
        elif choice == '3':
            create_sample_data()
            input("Press Enter to continue...")
            
        elif choice == '4':
            show_dataset_structure()
            input("Press Enter to continue...")
            
        elif choice == '5':
            train_models_interactive()
            input("Press Enter to continue...")
            
        elif choice == '6':
            start_server()
            
        elif choice == '0':
            print("\n👋 Goodbye!")
            break
            
        else:
            print("Invalid choice. Please try again.\n")
        
        print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
