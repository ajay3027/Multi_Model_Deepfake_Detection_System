"""
WINDOWS SAFE + COMPATIBLE VIDEO MODEL
Fixes:
- 500 upload errors
- ffmpeg missing crashes
- safer temp files
- better confidence
- uses trained face/audio models
"""

import cv2
import numpy as np
import librosa
import subprocess
import tempfile
import os
import shutil
from pathlib import Path

try:
    from .custom_face_model import FaceDetectionModel
    from .custom_audio_model import AudioDetectionModel
except:
    from custom_face_model import FaceDetectionModel
    from custom_audio_model import AudioDetectionModel


class VideoDetectionModel:
    def __init__(self, face_model_path=None, audio_model_path=None, device="cpu"):
        self.device = device

        self.face_model = FaceDetectionModel(
            model_path=face_model_path,
            device=device
        )

        self.audio_model = AudioDetectionModel(
            model_path=audio_model_path,
            device=device
        )

        # detect ffmpeg
        self.ffmpeg_cmd = self.find_ffmpeg()

    # =====================================================
    # FIND FFMPEG
    # =====================================================
    def find_ffmpeg(self):
        possible = [
            "ffmpeg",
            r"C:\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files\ffmpeg\bin\ffmpeg.exe"
        ]

        for p in possible:
            try:
                subprocess.run(
                    [p, "-version"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                return p
            except:
                continue

        return None

    # =====================================================
    # FRAME EXTRACTION
    # =====================================================
    def extract_frames(self, video_path, sample_rate=8):
        cap = cv2.VideoCapture(video_path)

        frames = []
        count = 0
        fps = cap.get(cv2.CAP_PROP_FPS)

        while True:
            ret, frame = cap.read()

            if not ret:
                break

            if count % sample_rate == 0:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(frame)

            count += 1

        cap.release()

        return frames, fps, count

    # =====================================================
    # FACE DETECTION
    # =====================================================
    def detect_faces(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)

        cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades +
            "haarcascade_frontalface_default.xml"
        )

        faces = cascade.detectMultiScale(gray, 1.2, 5)

        result = []

        for (x, y, w, h) in faces:
            result.append(frame[y:y+h, x:x+w])

        return result

    # =====================================================
    # EXTRACT AUDIO SAFELY
    # =====================================================
    def extract_audio(self, video_path):
        if self.ffmpeg_cmd is None:
            return None

        fd, wav_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)

        try:
            cmd = [
                self.ffmpeg_cmd,
                "-i", video_path,
                "-vn",
                "-acodec", "pcm_s16le",
                "-ar", "16000",
                "-ac", "1",
                "-y",
                wav_path
            ]

            subprocess.run(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            audio, sr = librosa.load(wav_path, sr=16000)

            if os.path.exists(wav_path):
                os.remove(wav_path)

            return audio

        except Exception as e:
            print("Audio extraction error:", e)

            try:
                if os.path.exists(wav_path):
                    os.remove(wav_path)
            except:
                pass

            return None

    # =====================================================
    # TEMPORAL ANALYSIS
    # =====================================================
    def temporal_score(self, probs):
        if len(probs) < 2:
            return 0.0

        diffs = np.abs(np.diff(probs))
        return min(float(np.mean(diffs)), 1.0)

    # =====================================================
    # MAIN PREDICT
    # =====================================================
    def predict(self,video_path,sample_rate=8,analyze_audio=True,return_frames=False):
        try:
            frames, fps, total_frames = self.extract_frames(video_path,sample_rate=sample_rate)
            if len(frames) == 0:
                return {
                    "label": "Error",
                    "confidence": 0.0,
                    "error": "No frames extracted"
                }

            frame_probs = []
            faces_per_frame = []

            # -------------------------------------
            # FACE ANALYSIS
            # -------------------------------------
            for frame in frames:
                faces = self.detect_faces(frame)
                faces_per_frame.append(len(faces))

                if len(faces) > 0:
                    vals = []

                    for face in faces[:2]:
                        r = self.face_model.predict(face, True)
                        vals.append(r["fake_probability"])

                    frame_probs.append(float(np.mean(vals)))

            if len(frame_probs) > 0:
                visual_fake = float(np.mean(frame_probs))
            else:
                visual_fake = 0.50

            # temporal inconsistency
            temporal = self.temporal_score(frame_probs)
            visual_fake += temporal * 0.10

            # -------------------------------------
            # AUDIO ANALYSIS
            # -------------------------------------
            audio_fake = None

            audio = None

            if analyze_audio:
                audio = self.extract_audio(video_path)

            if audio is not None and len(audio) > 1000:
                ar = self.audio_model.predict(audio, True)
                audio_fake = ar["fake_probability"]

            # -------------------------------------
            # FUSION
            # -------------------------------------
            if audio_fake is not None:
                final_fake = (
                    0.70 * visual_fake +
                    0.30 * audio_fake
                )
            else:
                final_fake = visual_fake

            final_fake = max(0.0, min(1.0, final_fake))

            label = (
                "Deepfake Detected"
                if final_fake >= 0.45
                else "Authentic"
            )

            confidence = 0.55 + abs(final_fake - 0.5) * 0.85
            confidence = min(max(confidence, 0.50), 0.96)

            result = {
                "label": label,
                "confidence": float(confidence),
                "fake_probability": float(final_fake),
                "real_probability": float(1 - final_fake),
                "total_frames": int(total_frames),
                "analyzed_frames": int(len(frames)),
                "fps": float(fps),
                "avg_faces_per_frame": float(np.mean(faces_per_frame))
                if len(faces_per_frame) > 0 else 0.0,
                "audio_used": audio_fake is not None
            }

            if return_frames:
                result["frame_fake_probabilities"] = frame_probs

            return result

        except Exception as e:
            return {
                "label": "Error",
                "confidence": 0.0,
                "error": str(e)
            }


if __name__ == "__main__":
    model = VideoDetectionModel(device="cpu")
    print("Compatible Video Model Ready")