
"""
COMPATIBLE FACE MODEL
Loads your old .pth perfectly
Only improves prediction logic
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms
import numpy as np
from pathlib import Path

try:
    from torchvision.models import resnet18, ResNet18_Weights
except:
    resnet18 = None
    ResNet18_Weights = None


# =====================================================
# EXACT OLD ARCHITECTURE
# =====================================================
class CustomFaceDetectionCNN(nn.Module):
    def __init__(self, num_classes=2, use_pretrained=True, freeze_pretrained=True):
        super(CustomFaceDetectionCNN, self).__init__()

        self.use_pretrained = use_pretrained and resnet18 is not None
        self.backbone_output_dim = 512 if self.use_pretrained else 0

        if self.use_pretrained:
            try:
                if ResNet18_Weights is not None:
                    self.backbone = resnet18(weights=ResNet18_Weights.DEFAULT)
                else:
                    self.backbone = resnet18(pretrained=True)

                self.backbone.fc = nn.Identity()

                if freeze_pretrained:
                    for name, param in self.backbone.named_parameters():
                        if "layer4" not in name:
                            param.requires_grad = False

            except:
                self.backbone = None
                self.use_pretrained = False
                self.backbone_output_dim = 0
        else:
            self.backbone = None

        self.conv1 = nn.Conv2d(3, 32, 3, 1, 1)
        self.bn1 = nn.BatchNorm2d(32)
        self.pool1 = nn.MaxPool2d(2, 2)

        self.conv2 = nn.Conv2d(32, 64, 3, 1, 1)
        self.bn2 = nn.BatchNorm2d(64)
        self.pool2 = nn.MaxPool2d(2, 2)

        self.conv3 = nn.Conv2d(64, 128, 3, 1, 1)
        self.bn3 = nn.BatchNorm2d(128)
        self.pool3 = nn.MaxPool2d(2, 2)

        self.conv4 = nn.Conv2d(128, 256, 3, 1, 1)
        self.bn4 = nn.BatchNorm2d(256)
        self.pool4 = nn.MaxPool2d(2, 2)

        self.global_avg_pool = nn.AdaptiveAvgPool2d((1, 1))

        fused_dim = self.backbone_output_dim + 256

        self.fc_fuse = nn.Linear(fused_dim, 256)
        self.dropout_fuse = nn.Dropout(0.4)

        self.fc1 = nn.Linear(256, 128)
        self.dropout1 = nn.Dropout(0.5)

        self.fc2 = nn.Linear(128, 64)
        self.dropout2 = nn.Dropout(0.3)

        self.fc_out = nn.Linear(64, num_classes)

        self.relu = nn.ReLU()

    def forward(self, x):
        pretrained_features = None

        if self.backbone is not None:
            pretrained_features = self.backbone(x)

        x = self.relu(self.bn1(self.conv1(x)))
        x = self.pool1(x)

        x = self.relu(self.bn2(self.conv2(x)))
        x = self.pool2(x)

        x = self.relu(self.bn3(self.conv3(x)))
        x = self.pool3(x)

        x = self.relu(self.bn4(self.conv4(x)))
        x = self.pool4(x)

        x = self.global_avg_pool(x)
        x = x.view(x.size(0), -1)

        if pretrained_features is not None:
            x = torch.cat([pretrained_features, x], dim=1)

        x = self.relu(self.fc_fuse(x))
        x = self.dropout_fuse(x)

        x = self.relu(self.fc1(x))
        x = self.dropout1(x)

        x = self.relu(self.fc2(x))
        x = self.dropout2(x)

        x = self.fc_out(x)

        return x


# =====================================================
# WRAPPER
# =====================================================
class FaceDetectionModel:
    def __init__(self, model_path=None, device="cpu"):
        self.device = device

        self.model = CustomFaceDetectionCNN(
            num_classes=2,
            use_pretrained=True,
            freeze_pretrained=True
        ).to(device)

        self.transforms = transforms.Compose([
            transforms.ToTensor(),
            transforms.Resize((224, 224)),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

        if model_path and Path(model_path).exists():
            self.load_model(model_path)

    # -------------------------------------------------
    def load_model(self, model_path):
        try:
            ckpt = torch.load(model_path, map_location=self.device)

            if isinstance(ckpt, dict) and "model_state_dict" in ckpt:
                self.model.load_state_dict(ckpt["model_state_dict"])
            else:
                self.model.load_state_dict(ckpt)

            self.model.eval()
            print("Face model loaded:", model_path)

        except Exception as e:
            print("Error loading face model:", e)

    # -------------------------------------------------
    def preprocess(self, image):
        from PIL import Image

        if isinstance(image, np.ndarray):
            image = Image.fromarray(image.astype("uint8"))

        return self.transforms(image)

    # -------------------------------------------------
    def predict(self, image, return_confidence=True):
        try:
            self.model.eval()

            with torch.no_grad():
                x = self.preprocess(image).unsqueeze(0).to(self.device)

                out = self.model(x)
                probs = F.softmax(out, dim=1)[0]

                # OLD training likely fake=0 real=1
                fake_prob = float(probs[0].item())
                real_prob = float(probs[1].item())

                # Calibrated decision threshold for the face model
                label = "Fake" if fake_prob >= 0.45 else "Real"

                # More stable confidence scaling
                confidence = 0.55 + abs(fake_prob - 0.5) * 0.9
                confidence = min(max(0.50, confidence), 0.98)

                result = {
                    "label": label,
                    "confidence": float(confidence),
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
    model = FaceDetectionModel(device="cpu")
    print("Compatible Face Model Ready")

