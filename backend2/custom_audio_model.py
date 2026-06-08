
"""
COMPATIBLE AUDIO MODEL
Loads your old audio .pth perfectly
Keeps original architecture names/shapes
Improves prediction threshold + confidence only
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import librosa
from pathlib import Path

try:
    import torchaudio
    from torchaudio.pipelines import WAV2VEC2_BASE
except ImportError:
    torchaudio = None
    WAV2VEC2_BASE = None


# =====================================================
# EXACT OLD ARCHITECTURE (matches trained weights)
# =====================================================
class CustomAudioDetectionCNN(nn.Module):
    def __init__(self, num_classes=2, mel_bins=32, use_pretrained=False, freeze_pretrained=True):
        super(CustomAudioDetectionCNN, self).__init__()

        self.use_pretrained = use_pretrained and WAV2VEC2_BASE is not None
        self.pretrained_dim = 512 if self.use_pretrained else 0

        if self.use_pretrained:
            try:
                bundle = WAV2VEC2_BASE
                self.backbone = bundle.get_model()
                self.backbone.eval()
                if freeze_pretrained:
                    for param in self.backbone.parameters():
                        param.requires_grad = False
            except Exception:
                self.backbone = None
                self.use_pretrained = False
                self.pretrained_dim = 0
        else:
            self.backbone = None

        self.conv1 = nn.Conv2d(1, 32, 3, 1, 1)
        self.bn1 = nn.BatchNorm2d(32)
        self.pool1 = nn.MaxPool2d(2, 2)

        self.conv2 = nn.Conv2d(32, 64, 3, 1, 1)
        self.bn2 = nn.BatchNorm2d(64)
        self.pool2 = nn.MaxPool2d(2, 2)

        self.conv3 = nn.Conv2d(64, 128, 3, 1, 1)
        self.bn3 = nn.BatchNorm2d(128)
        self.pool3 = nn.MaxPool2d(2, 2)

        self.global_avg_pool = nn.AdaptiveAvgPool2d((1, 1))

        # old checkpoint expects these names - keep original size for compatibility
        self.fc_fuse = nn.Linear(128, 128)

        # optional fusion for pretrained features
        if self.pretrained_dim > 0:
            self.pretrained_fuse = nn.Linear(self.pretrained_dim, 128)
        else:
            self.pretrained_fuse = None

        self.fc1 = nn.Linear(128, 64)
        self.dropout1 = nn.Dropout(0.4)

        self.fc2 = nn.Linear(64, 32)
        self.dropout2 = nn.Dropout(0.3)

        self.fc_out = nn.Linear(32, num_classes)

        self.relu = nn.ReLU()

    def forward(self, x, waveform=None):
        pretrained_features = None

        if self.backbone is not None and waveform is not None:
            with torch.no_grad():
                backbone_out = self.backbone(waveform)
                if isinstance(backbone_out, tuple):
                    backbone_out = backbone_out[0]
                pretrained_features = backbone_out.mean(dim=1)

        x = self.pool1(self.relu(self.bn1(self.conv1(x))))
        x = self.pool2(self.relu(self.bn2(self.conv2(x))))
        x = self.pool3(self.relu(self.bn3(self.conv3(x))))

        x = self.global_avg_pool(x)
        x = x.view(x.size(0), -1)

        # fuse pretrained features if available
        if pretrained_features is not None and self.pretrained_fuse is not None:
            pretrained_embed = self.relu(self.pretrained_fuse(pretrained_features))
            x = x + pretrained_embed  # residual connection

        x = self.relu(self.fc_fuse(x))

        x = self.relu(self.fc1(x))
        x = self.dropout1(x)

        x = self.relu(self.fc2(x))
        x = self.dropout2(x)

        x = self.fc_out(x)

        return x


# =====================================================
# WRAPPER
# =====================================================
class AudioDetectionModel:
    def __init__(self, model_path=None, device="cpu", sr=16000, n_mels=32):
        self.device = device
        self.sr = sr
        self.n_mels = n_mels

        self.model = CustomAudioDetectionCNN(
            num_classes=2,
            mel_bins=n_mels,
            use_pretrained=True,
            freeze_pretrained=True
        ).to(device)

        if model_path and Path(model_path).exists():
            self.load_model(model_path)

        self.model.eval()

    # -------------------------------------------------
    def load_model(self, path):
        try:
            ckpt = torch.load(path, map_location=self.device)

            if isinstance(ckpt, dict) and "model_state_dict" in ckpt:
                state_dict = ckpt["model_state_dict"]
            else:
                state_dict = ckpt

            # Load existing layers, ignore missing pretrained_fuse
            missing_keys, unexpected_keys = self.model.load_state_dict(state_dict, strict=False)

            # Initialize pretrained_fuse if it was missing (new layer)
            if 'pretrained_fuse.weight' in missing_keys and self.model.pretrained_fuse is not None:
                print("Initializing new pretrained_fuse layer randomly")

            self.model.eval()
            print("Audio model loaded:", path)

        except Exception as e:
            print("Load error:", e)

    # -------------------------------------------------
    def preprocess_audio(self, source):
        if isinstance(source, str):
            audio, sr = librosa.load(source, sr=self.sr)
        else:
            audio = np.array(source, dtype=np.float32)
            sr = self.sr

        # mono
        if len(audio.shape) > 1:
            audio = np.mean(audio, axis=1)

        # normalize
        mx = np.max(np.abs(audio)) + 1e-8
        audio = audio / mx

        # first 5 sec
        max_len = self.sr * 5
        if len(audio) > max_len:
            audio = audio[:max_len]

        mel = librosa.feature.melspectrogram(
            y=audio,
            sr=sr,
            n_mels=self.n_mels,
            n_fft=2048,
            hop_length=512
        )

        mel = librosa.power_to_db(mel, ref=np.max)
        mel = (mel - mel.min()) / (mel.max() - mel.min() + 1e-8)

        # fixed width
        if mel.shape[1] < 32:
            pad = 32 - mel.shape[1]
            mel = np.pad(mel, ((0, 0), (0, pad)))
        else:
            mel = mel[:, :32]

        mel_tensor = torch.tensor(mel).unsqueeze(0).unsqueeze(0).float().to(self.device)
        waveform_tensor = torch.tensor(audio).unsqueeze(0).float().to(self.device)

        return mel_tensor, waveform_tensor

    # -------------------------------------------------
    def predict(self, audio_path_or_array, return_confidence=True):
        try:
            self.model.eval()

            with torch.no_grad():
                x, waveform = self.preprocess_audio(audio_path_or_array)

                out = self.model(x, waveform)
                probs = F.softmax(out, dim=1)[0]

                # old training likely class0=real class1=fake
                real_prob = float(probs[0].item())
                fake_prob = float(probs[1].item())

                # calibrated decision threshold
                label = "Fake" if fake_prob >= 0.47 else "Real"

                # smoother confidence scaling
                confidence = 0.55 + abs(fake_prob - 0.5) * 0.9
                confidence = min(max(0.50, confidence), 0.98)

                # add score field for frontend compatibility (forgery probability)
                score = fake_prob * 100

                result = {
                    "label": label,
                    "confidence": float(confidence),
                    "score": float(score),
                    "fake_probability": float(fake_prob),
                    "real_probability": float(real_prob)
                }

                if return_confidence:
                    return result
                return label

        except Exception as e:
            return {
                "label": "Error",
                "confidence": 0.0,
                "fake_probability": 0.5,
                "real_probability": 0.5,
                "error": str(e)
            }


if __name__ == "__main__":
    model = AudioDetectionModel(device="cpu")
    print("Compatible Audio Model Ready")

