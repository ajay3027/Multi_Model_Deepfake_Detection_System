from pathlib import Path
from typing import Dict, List, Optional

from .config import (
    DATASETS_DIR,
    FACE_DATASET_DIR,
    AUDIO_DATASET_DIR,
    IMAGE_DATASET_DIR,
    VIDEO_DATASET_DIR
)

DATASET_EXTENSIONS = {
    'image': ['*.png', '*.jpg', '*.jpeg', '*.bmp', '*.gif'],
    'audio': ['*.wav', '*.mp3', '*.flac', '*.m4a'],
    'video': ['*.mp4', '*.avi', '*.mov', '*.mkv', '*.webm'],
    'document': ['*.txt', '*.pdf', '*.docx', '*.doc']
}

DEFAULT_CLASS_LABELS = ('real', 'fake')


def gather_files_by_class(
    root_dir: Path,
    class_labels: Optional[List[str]] = None,
    extensions: Optional[List[str]] = None
) -> Dict[str, List[Path]]:
    """Return a dictionary of dataset files grouped by class label."""
    root_dir = Path(root_dir)
    class_labels = list(class_labels or DEFAULT_CLASS_LABELS)
    extensions = extensions or [ext for exts in DATASET_EXTENSIONS.values() for ext in exts]

    results = {}
    for label in class_labels:
        label_dir = root_dir / label
        files = []
        if label_dir.exists() and label_dir.is_dir():
            for ext in extensions:
                files.extend(sorted(label_dir.rglob(ext)))
        results[label] = files

    return results


def count_dataset_files(root_dir: Path, class_labels: Optional[List[str]] = None) -> Dict[str, int]:
    """Return counts of dataset files for each class label."""
    files_by_class = gather_files_by_class(root_dir, class_labels)
    return {label: len(paths) for label, paths in files_by_class.items()}


def summarize_dataset(root_dir: Path, class_labels: Optional[List[str]] = None) -> Dict[str, object]:
    """Return a summary for a dataset root."""
    root_dir = Path(root_dir)
    class_labels = list(class_labels or DEFAULT_CLASS_LABELS)
    summary = {
        'dataset_root': str(root_dir),
        'exists': root_dir.exists(),
        'class_counts': {},
        'sample_files': {}
    }

    if not root_dir.exists():
        return summary

    files_by_class = gather_files_by_class(root_dir, class_labels)
    for label, paths in files_by_class.items():
        summary['class_counts'][label] = len(paths)
        summary['sample_files'][label] = [str(path) for path in paths[:5]]

    return summary


def summarize_all_datasets(dataset_roots: Optional[Dict[str, Path]] = None) -> Dict[str, Dict]:
    """Return summaries for all known dataset modalities."""
    if dataset_roots is None:
        dataset_roots = {
            'face': FACE_DATASET_DIR,
            'audio': AUDIO_DATASET_DIR,
            'image': IMAGE_DATASET_DIR,
            'video': VIDEO_DATASET_DIR,
        }

    summaries = {}
    for modality, path in dataset_roots.items():
        summaries[modality] = summarize_dataset(path)

    return summaries
