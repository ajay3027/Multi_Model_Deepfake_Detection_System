"""
Training Scripts for Custom Models
Includes data loading, training loops, and evaluation
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, WeightedRandomSampler
import numpy as np
import random
from pathlib import Path
import json
from tqdm import tqdm
import matplotlib.pyplot as plt

from .dataset_utils import gather_files_by_class


class DeepfakeDataset(Dataset):
    """
    Generic dataset for deepfake detection
    Supports face, image, and audio modalities
    """
    
    def __init__(self, image_paths, labels, transforms=None, modality='face'):
        self.image_paths = image_paths
        self.labels = labels
        self.transforms = transforms
        self.modality = modality
    
    def __len__(self):
        return len(self.image_paths)
    
    def __getitem__(self, idx):
        path = self.image_paths[idx]
        label = self.labels[idx]
        
        if self.modality in ['face', 'image']:
            from PIL import Image
            image = Image.open(path).convert('RGB')
            
            if self.transforms:
                image = self.transforms(image)
            
            return image, label
        
        elif self.modality == 'audio':
            import librosa
            audio, sr = librosa.load(path, sr=16000)
            
            if self.transforms:
                audio = self.transforms(audio)
            else:
                # Default: convert to mel-spectrogram
                mel_spec = librosa.feature.melspectrogram(y=audio, sr=sr, n_mels=32)
                mel_spec = librosa.power_to_db(mel_spec, ref=np.max)
                mel_spec = (mel_spec - mel_spec.min()) / (mel_spec.max() - mel_spec.min() + 1e-8)
                
                if mel_spec.shape[1] < 32:
                    mel_spec = np.pad(mel_spec, ((0, 0), (0, 32 - mel_spec.shape[1])))
                else:
                    mel_spec = mel_spec[:, :32]
                
                audio = torch.from_numpy(mel_spec).float().unsqueeze(0)
            
            return audio, label


class Trainer:
    """
    General trainer for deepfake detection models
    """
    
    def __init__(self, model, device='cpu', learning_rate=0.001, class_weights=None):
        self.device = device
        self.model = model.to(self.device)
        if hasattr(self.device, 'type') and self.device.type == 'cuda':
            torch.backends.cudnn.benchmark = True
        self.criterion = nn.CrossEntropyLoss(
            weight=class_weights.to(self.device) if class_weights is not None else None
        )
        self.optimizer = optim.Adam(self.model.parameters(), lr=learning_rate)
        self.train_losses = []
        self.val_losses = []
        self.train_accs = []
        self.val_accs = []
    
    def train_epoch(self, train_loader):
        """Train for one epoch"""
        self.model.train()
        total_loss = 0
        correct = 0
        total = 0
        
        progress_bar = tqdm(train_loader, desc='Training')
        for inputs, labels in progress_bar:
            inputs = inputs.to(self.device)
            labels = labels.to(self.device)
            
            self.optimizer.zero_grad()
            outputs = self.model(inputs)
            loss = self.criterion(outputs, labels)
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
            progress_bar.set_postfix({
                'loss': f'{loss.item():.4f}',
                'acc': f'{correct/total:.4f}'
            })
        
        avg_loss = total_loss / len(train_loader)
        avg_acc = correct / total
        
        self.train_losses.append(avg_loss)
        self.train_accs.append(avg_acc)
        
        return avg_loss, avg_acc
    
    def validate(self, val_loader):
        """Validate the model"""
        self.model.eval()
        total_loss = 0
        correct = 0
        total = 0
        
        with torch.no_grad():
            progress_bar = tqdm(val_loader, desc='Validating')
            for inputs, labels in progress_bar:
                inputs = inputs.to(self.device)
                labels = labels.to(self.device)
                
                outputs = self.model(inputs)
                loss = self.criterion(outputs, labels)
                
                total_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
                
                progress_bar.set_postfix({
                    'loss': f'{loss.item():.4f}',
                    'acc': f'{correct/total:.4f}'
                })
        
        avg_loss = total_loss / len(val_loader)
        avg_acc = correct / total
        
        self.val_losses.append(avg_loss)
        self.val_accs.append(avg_acc)
        
        return avg_loss, avg_acc
    
    def train(self, train_loader, val_loader=None, epochs=50, save_path=None):
        """
        Train the model
        """
        best_val_acc = 0
        patience = 10
        patience_counter = 0
        
        for epoch in range(epochs):
            print(f"\nEpoch {epoch + 1}/{epochs}")
            
            # Train
            train_loss, train_acc = self.train_epoch(train_loader)
            print(f"Train - Loss: {train_loss:.4f}, Acc: {train_acc:.4f}")
            
            # Validate
            if val_loader:
                val_loss, val_acc = self.validate(val_loader)
                print(f"Val - Loss: {val_loss:.4f}, Acc: {val_acc:.4f}")
                
                # Early stopping
                if val_acc > best_val_acc:
                    best_val_acc = val_acc
                    patience_counter = 0
                    
                    if save_path:
                        self.save_checkpoint(save_path)
                        print(f"Saved best model (val_acc: {val_acc:.4f})")
                else:
                    patience_counter += 1
                    if patience_counter >= patience:
                        print(f"Early stopping at epoch {epoch + 1}")
                        break
        
        return {
            'train_losses': self.train_losses,
            'val_losses': self.val_losses,
            'train_accs': self.train_accs,
            'val_accs': self.val_accs
        }
    
    def save_checkpoint(self, save_path):
        """Save model checkpoint"""
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'train_losses': self.train_losses,
            'val_losses': self.val_losses,
            'train_accs': self.train_accs,
            'val_accs': self.val_accs
        }, save_path)
    
    def plot_training_history(self, save_path=None):
        """Plot training history"""
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        
        # Loss
        axes[0].plot(self.train_losses, label='Train')
        if self.val_losses:
            axes[0].plot(self.val_losses, label='Val')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Loss')
        axes[0].set_title('Training Loss')
        axes[0].legend()
        axes[0].grid(True)
        
        # Accuracy
        axes[1].plot(self.train_accs, label='Train')
        if self.val_accs:
            axes[1].plot(self.val_accs, label='Val')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Accuracy')
        axes[1].set_title('Training Accuracy')
        axes[1].legend()
        axes[1].grid(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path)
            print(f"Training history saved to {save_path}")
        else:
            plt.show()


def create_weighted_sampler(labels):
    """Create a sampler that balances classes during training."""
    if not labels:
        return None
    labels_tensor = torch.tensor(list(labels), dtype=torch.long)
    num_classes = int(labels_tensor.max().item()) + 1
    class_sample_count = torch.bincount(labels_tensor, minlength=num_classes).float()
    class_weights = len(labels_tensor) / (class_sample_count + 1e-8)
    sample_weights = class_weights[labels_tensor]
    return WeightedRandomSampler(sample_weights, num_samples=len(sample_weights), replacement=True)


def compute_class_weights(labels):
    """Compute class weights for weighted loss on imbalanced data."""
    if not labels:
        return None
    labels_tensor = torch.tensor(list(labels), dtype=torch.long)
    num_classes = int(labels_tensor.max().item()) + 1
    class_sample_count = torch.bincount(labels_tensor, minlength=num_classes).float()
    return len(labels_tensor) / (class_sample_count + 1e-8)


def balance_dataset(inputs, labels, strategy='oversample'):
    """Balance dataset by oversampling or undersampling the training classes."""
    if strategy not in ('oversample', 'undersample'):
        raise ValueError("strategy must be 'oversample' or 'undersample'")
    if not labels:
        return [], []

    inputs = list(inputs)
    labels = list(labels)
    class_groups = {}
    for item, label in zip(inputs, labels):
        class_groups.setdefault(label, []).append(item)

    counts = {label: len(items) for label, items in class_groups.items()}
    if len(counts) <= 1:
        return inputs, labels

    if strategy == 'oversample':
        target_count = max(counts.values())
    else:
        target_count = min(counts.values())

    balanced_inputs = []
    balanced_labels = []
    for label, items in class_groups.items():
        if strategy == 'oversample':
            if len(items) < target_count:
                items = items + random.choices(items, k=target_count - len(items))
            else:
                items = items[:target_count]
        else:
            items = random.sample(items, target_count)

        balanced_inputs.extend(items)
        balanced_labels.extend([label] * len(items))

    combined = list(zip(balanced_inputs, balanced_labels))
    random.shuffle(combined)
    balanced_inputs, balanced_labels = zip(*combined)
    return list(balanced_inputs), list(balanced_labels)


def train_face_model(data_dir, output_path, batch_size=32, epochs=50, val_split=0.2, limit_samples=None):
    """
    Train custom face detection model
    
    Expected directory structure:
    data_dir/
        real/
            image1.jpg
            image2.jpg
            ...
        fake/
            image1.jpg
            image2.jpg
            ...
    
    Args:
        limit_samples: If set to a number, use only that many samples per class for fast testing.
            Default is None, which uses the full dataset.
    """
    from torchvision import transforms
    from .custom_face_model import FaceDetectionModel
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Prepare data
    files_by_class = gather_files_by_class(Path(data_dir), class_labels=['real', 'fake'])
    real_images = files_by_class.get('real', [])
    fake_images = files_by_class.get('fake', [])
    
    # LIMIT SAMPLES FOR FAST TRAINING
    if limit_samples is not None:
        real_images = real_images[:limit_samples]
        fake_images = fake_images[:limit_samples]
    
    all_images = real_images + fake_images
    all_labels = [0] * len(real_images) + [1] * len(fake_images)
    
    # Shuffle before train/validation split so both classes appear in each split
    combined = list(zip(all_images, all_labels))
    random.shuffle(combined)
    if combined:
        all_images, all_labels = zip(*combined)
    else:
        all_images, all_labels = [], []
    
    # Train-val split
    n_train = int(len(all_images) * (1 - val_split))
    train_images = all_images[:n_train]
    train_labels = all_labels[:n_train]
    val_images = all_images[n_train:]
    val_labels = all_labels[n_train:]
    
    # Balance training data by oversampling the smaller class
    train_images, train_labels = balance_dataset(train_images, train_labels, strategy='oversample')
    
    # Transforms
    train_transforms = transforms.Compose([
        transforms.ToTensor(),
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])
    
    val_transforms = transforms.Compose([
        transforms.ToTensor(),
        transforms.Resize((224, 224)),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])
    
    # Create datasets
    train_dataset = DeepfakeDataset(
        [str(p) for p in train_images],
        train_labels,
        transforms=train_transforms,
        modality='face'
    )
    val_dataset = DeepfakeDataset(
        [str(p) for p in val_images],
        val_labels,
        transforms=val_transforms,
        modality='face'
    )
    
    # Create data sampler and dataloaders
    train_sampler = create_weighted_sampler(train_labels)
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        sampler=train_sampler,
        shuffle=False if train_sampler is not None else True,
        num_workers=4,
        pin_memory=(device.type == 'cuda')
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=4,
        pin_memory=(device.type == 'cuda')
    )
    
    # Model and trainer
    model = FaceDetectionModel(device=device)
    class_weights = compute_class_weights(train_labels)
    trainer = Trainer(model.model, device=device, class_weights=class_weights)
    
    # Train
    print(f"Training on {len(train_images)} images, validating on {len(val_images)} images")
    history = trainer.train(train_loader, val_loader, epochs=epochs, save_path=output_path)
    
    # Save final model
    model.save_model(output_path)
    
    # Plot and save history
    trainer.plot_training_history(str(Path(output_path).parent / 'training_history.png'))
    
    return history


def train_image_model(data_dir, output_path, batch_size=32, epochs=50, val_split=0.2, limit_samples=None):
    """
    Train custom image detection model using an image-specific backbone.
    
    Expected directory structure:
    data_dir/
        real/
            image1.jpg
            image2.jpg
            ...
        fake/
            image1.jpg
            image2.jpg
            ...
    
    Args:
        limit_samples: If set to a number, use only that many samples per class for fast testing.
            Default is None, which uses the full dataset.
    """
    from torchvision import transforms
    from .custom_image_model import ImageDetectionModel

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")

    # Prepare data
    files_by_class = gather_files_by_class(Path(data_dir), class_labels=['real', 'fake'])
    real_images = files_by_class.get('real', [])
    fake_images = files_by_class.get('fake', [])

    if limit_samples is not None:
        real_images = real_images[:limit_samples]
        fake_images = fake_images[:limit_samples]

    all_images = real_images + fake_images
    all_labels = [0] * len(real_images) + [1] * len(fake_images)

    combined = list(zip(all_images, all_labels))
    random.shuffle(combined)
    if combined:
        all_images, all_labels = zip(*combined)
    else:
        all_images, all_labels = [], []

    n_train = int(len(all_images) * (1 - val_split))
    train_images = all_images[:n_train]
    train_labels = all_labels[:n_train]
    val_images = all_images[n_train:]
    val_labels = all_labels[n_train:]

    train_images, train_labels = balance_dataset(train_images, train_labels, strategy='oversample')

    train_transforms = transforms.Compose([
        transforms.ToTensor(),
        transforms.Resize((256, 256)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])

    val_transforms = transforms.Compose([
        transforms.ToTensor(),
        transforms.Resize((256, 256)),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])

    train_dataset = DeepfakeDataset(
        [str(p) for p in train_images],
        train_labels,
        transforms=train_transforms,
        modality='image'
    )
    val_dataset = DeepfakeDataset(
        [str(p) for p in val_images],
        val_labels,
        transforms=val_transforms,
        modality='image'
    )

    train_sampler = create_weighted_sampler(train_labels)
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        sampler=train_sampler,
        shuffle=False if train_sampler is not None else True,
        num_workers=4,
        pin_memory=(device.type == 'cuda')
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=4,
        pin_memory=(device.type == 'cuda')
    )

    model = ImageDetectionModel(device=device)
    class_weights = compute_class_weights(train_labels)
    trainer = Trainer(model.model, device=device, class_weights=class_weights)

    print(f"Training on {len(train_images)} images, validating on {len(val_images)} images")
    history = trainer.train(train_loader, val_loader, epochs=epochs, save_path=output_path)

    model.save_model(output_path)
    trainer.plot_training_history(str(Path(output_path).parent / 'training_history.png'))
    return history


def train_audio_model(data_dir, output_path, batch_size=32, epochs=50, val_split=0.2, limit_samples=None):
    """
    Train custom audio detection model
    
    Expected directory structure:
    data_dir/
        real/
            audio1.wav
            audio2.wav
            ...
        fake/
            audio1.wav
            audio2.wav
            ...
    
    Args:
        limit_samples: If set to a number, use only that many samples per class for fast testing.
            Default is None, which uses the full dataset.
    """
    from .custom_audio_model import AudioDetectionModel
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Prepare data
    files_by_class = gather_files_by_class(
        Path(data_dir),
        class_labels=['real', 'fake'],
        extensions=['*.wav', '*.mp3', '*.flac', '*.m4a']
    )
    real_audios = files_by_class.get('real', [])
    fake_audios = files_by_class.get('fake', [])
    
    # LIMIT SAMPLES FOR FAST TRAINING
    if limit_samples is not None:
        real_audios = real_audios[:limit_samples]
        fake_audios = fake_audios[:limit_samples]
    
    all_audios = real_audios + fake_audios
    all_labels = [0] * len(real_audios) + [1] * len(fake_audios)
    
    # Shuffle before train/validation split so both classes appear in each split
    combined = list(zip(all_audios, all_labels))
    random.shuffle(combined)
    if combined:
        all_audios, all_labels = zip(*combined)
    else:
        all_audios, all_labels = [], []
    
    # Train-val split
    n_train = int(len(all_audios) * (1 - val_split))
    train_audios = all_audios[:n_train]
    train_labels = all_labels[:n_train]
    val_audios = all_audios[n_train:]
    val_labels = all_labels[n_train:]
    
    # Balance training data by oversampling the smaller class
    train_audios, train_labels = balance_dataset(train_audios, train_labels, strategy='oversample')
    
    # Create datasets
    train_dataset = DeepfakeDataset(
        [str(p) for p in train_audios],
        train_labels,
        modality='audio'
    )
    val_dataset = DeepfakeDataset(
        [str(p) for p in val_audios],
        val_labels,
        modality='audio'
    )
    
    # Create data sampler and dataloaders
    train_sampler = create_weighted_sampler(train_labels)
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        sampler=train_sampler,
        shuffle=False if train_sampler is not None else True,
        num_workers=4,
        pin_memory=(device.type == 'cuda')
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=4,
        pin_memory=(device.type == 'cuda')
    )
    
    # Model and trainer
    model = AudioDetectionModel(device=device)
    class_weights = compute_class_weights(train_labels)
    trainer = Trainer(model.model, device=device, class_weights=class_weights)
    
    # Train
    print(f"Training on {len(train_audios)} audios, validating on {len(val_audios)} audios")
    history = trainer.train(train_loader, val_loader, epochs=epochs, save_path=output_path)
    
    # Save final model
    model.save_model(output_path)
    
    # Plot and save history
    trainer.plot_training_history(str(Path(output_path).parent / 'training_history.png'))
    
    return history


if __name__ == "__main__":
    print("Training script loaded. Use train_face_model() or train_audio_model() functions.")
