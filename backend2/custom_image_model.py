
"""
COMPATIBLE IMAGE MODEL
Loads your old image .pth perfectly
Uses compatible architecture + better prediction logic
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import cv2
from pathlib import Path
from PIL import Image
from torchvision import transforms

try:
    from .custom_face_model import FaceDetectionModel
except:
    from custom_face_model import FaceDetectionModel

try:
    from torchvision.models import resnet18, ResNet18_Weights
except:
    resnet18 = None
    ResNet18_Weights = None


# =====================================================
# EXACT OLD ARCHITECTURE
# =====================================================
class CustomImageDetectionCNN(nn.Module):
    def __init__(self, num_classes=2, use_pretrained=True, freeze_pretrained=True):
        super(CustomImageDetectionCNN, self).__init__()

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
        feat = None

        if self.backbone is not None:
            feat = self.backbone(x)

        x = self.pool1(self.relu(self.bn1(self.conv1(x))))
        x = self.pool2(self.relu(self.bn2(self.conv2(x))))
        x = self.pool3(self.relu(self.bn3(self.conv3(x))))
        x = self.pool4(self.relu(self.bn4(self.conv4(x))))

        x = self.global_avg_pool(x)
        x = x.view(x.size(0), -1)

        if feat is not None:
            x = torch.cat([feat, x], dim=1)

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
class ImageDetectionModel:
    def __init__(self, model_path=None, face_model_path=None, device="cpu"):
        self.device = device

        self.model = CustomImageDetectionCNN(
            num_classes=2,
            use_pretrained=True,
            freeze_pretrained=True
        ).to(device)

        self.transforms = transforms.Compose([
            transforms.ToTensor(),
            transforms.Resize((256, 256)),
            transforms.Normalize(
                mean=[0.485,0.456,0.406],
                std=[0.229,0.224,0.225]
            )
        ])

        self.face_model = None

        if face_model_path and Path(face_model_path).exists():
            self.face_model = FaceDetectionModel(
                model_path=face_model_path,
                device=device
            )

        if model_path and Path(model_path).exists():
            self.load_model(model_path)

    # -------------------------------------------------
    def load_model(self, path):
        try:
            ckpt = torch.load(path, map_location=self.device)

            if isinstance(ckpt, dict) and "model_state_dict" in ckpt:
                self.model.load_state_dict(ckpt["model_state_dict"])
            else:
                self.model.load_state_dict(ckpt)

            self.model.eval()
            print("Image model loaded:", path)

        except Exception as e:
            print("Load error:", e)

    # -------------------------------------------------
    def preprocess(self, image):
        if isinstance(image, str):
            image = Image.open(image).convert("RGB")
        elif isinstance(image, np.ndarray):
            image = Image.fromarray(image.astype("uint8"))

        return self.transforms(image)

    # -------------------------------------------------
    def detect_faces(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

        cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades +
            "haarcascade_frontalface_default.xml"
        )

        faces = cascade.detectMultiScale(gray, 1.2, 5)

        output = []
        for (x,y,w,h) in faces:
            output.append(img[y:y+h, x:x+w])

        return output

    # -------------------------------------------------
    def predict(self, image_input, return_features=False):
        try:
            self.model.eval()

            if isinstance(image_input, str):
                img = cv2.imread(image_input)
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            else:
                img = image_input

            with torch.no_grad():
                x = self.preprocess(image_input).unsqueeze(0).to(self.device)

                out = self.model(x)
                probs = F.softmax(out, dim=1)[0]

                image_fake_prob = float(probs[0].item())

            face_fake_prob = None

            if self.face_model is not None:
                faces = self.detect_faces(img)

                if len(faces) > 0:
                    vals = []

                    for face in faces[:3]:
                        r = self.face_model.predict(face, True)
                        vals.append(r["fake_probability"])

                    face_fake_prob = float(np.mean(vals))

            # Better fusion with face evidence
            if face_fake_prob is not None:
                final_fake_prob = (
                    0.70 * image_fake_prob +
                    0.30 * face_fake_prob
                )
            else:
                final_fake_prob = image_fake_prob

            label = "Fake" if final_fake_prob >= 0.45 else "Real"

            confidence = 0.55 + abs(final_fake_prob - 0.5) * 0.9
            confidence = min(max(0.50, confidence), 0.98)

            return {
                "label": label,
                "confidence": float(confidence),
                "fake_probability": float(final_fake_prob),
                "real_probability": float(1 - final_fake_prob),
                "face_detected": face_fake_prob is not None
            }

        except Exception as e:
            return {
                "label": "Error",
                "confidence": 0.0,
                "fake_probability": 0.5,
                "real_probability": 0.5,
                "error": str(e)
            }


if __name__ == "__main__":
    model = ImageDetectionModel(device="cpu")
    print("Compatible Image Model Ready")

