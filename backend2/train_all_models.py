from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend2.training import train_face_model, train_audio_model, train_image_model


if __name__ == '__main__':
    base_dir = Path(__file__).parent
    models_dir = base_dir / 'models'
    models_dir.mkdir(parents=True, exist_ok=True)

    print('Starting all-model training...')

    face_data = Path(__file__).parent.parent / 'datasets' / 'face'
    audio_data = Path(__file__).parent.parent / 'datasets' / 'audio'
    image_data = Path(__file__).parent.parent / 'datasets' / 'image'

    if not face_data.exists():
        raise FileNotFoundError(f'Face dataset not found: {face_data}')
    if not audio_data.exists():
        raise FileNotFoundError(f'Audio dataset not found: {audio_data}')
    if not image_data.exists():
        raise FileNotFoundError(f'Image dataset not found: {image_data}')

    print('Training face model...')
    train_face_model(str(face_data), str(models_dir / 'face_detection_model.pth'), batch_size=16, epochs=30, limit_samples=None)

    print('\nTraining audio model...')
    train_audio_model(str(audio_data), str(models_dir / 'audio_detection_model.pth'), batch_size=16, epochs=30, limit_samples=None)

    print('\nTraining image model...')
    train_image_model(str(image_data), str(models_dir / 'image_detection_model.pth'), batch_size=16, epochs=30, limit_samples=None)

    print('\nAll models finished training.')
