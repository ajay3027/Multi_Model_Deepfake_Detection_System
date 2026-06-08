"""
openai_integration.py
QUOTA-SAFE GEMINI VERSION
- Uses Gemini first
- Short prompts
- Retries multiple models
- Handles 429 gracefully
- Falls back to local summary
"""

import os
import json
import time
import logging
import requests

logger = logging.getLogger(__name__)


class LLMAnalyzer:
    def __init__(self):
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")

        if self.gemini_key:
            self.provider = "gemini"
        elif self.openai_key:
            self.provider = "openai"
        else:
            self.provider = "local"

        self.model = "gemini-1.5-flash-latest"

        self.gemini_models = [
            "gemini-2.0-flash"
        ]

    # ------------------------------------------
    def is_enabled(self):
        return self.provider != "local"

    # ------------------------------------------
    # GEMINI SAFE REQUEST
    # ------------------------------------------
    def ask_gemini_model(self, model_name, prompt):
        try:
            url = (
                f"https://generativelanguage.googleapis.com/"
                f"v1beta/models/{model_name}:generateContent"
                f"?key={self.gemini_key}"
            )

            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.2,
                    "maxOutputTokens": 100
                }
            }

            r = requests.post(
                url,
                json=payload,
                timeout=25
            )

            if r.status_code == 429:
                logger.warning(
                    f"{model_name} quota hit"
                )
                return None

            if r.status_code == 404:
                logger.warning(
                    f"{model_name} not found"
                )
                return None

            r.raise_for_status()

            data = r.json()

            return data["candidates"][0]["content"]["parts"][0]["text"]

        except Exception as e:
            logger.warning(
                f"{model_name} failed: {e}"
            )
            return None

    # ------------------------------------------
    def ask_gemini(self, prompt):

        for model_name in self.gemini_models:

            text = self.ask_gemini_model(
                model_name,
                prompt
            )

            if text:
                self.model = model_name
                return text

            time.sleep(1)

        return None

    # ------------------------------------------
    # OPENAI OPTIONAL
    # ------------------------------------------
    def ask_openai(self, prompt):
        try:
            headers = {
                "Authorization":
                f"Bearer {self.openai_key}",
                "Content-Type":
                "application/json"
            }

            payload = {
                "model": "gpt-4.1-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.2,
                "max_tokens": 100
            }

            r = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=25
            )

            r.raise_for_status()

            data = r.json()

            return data["choices"][0]["message"]["content"]

        except Exception as e:
            logger.warning(
                f"OpenAI failed: {e}"
            )
            return None

    # ------------------------------------------
    # LOCAL FALLBACK
    # ------------------------------------------
    def local_summary(self, result, media_type):

        fake = float(
            result.get("fake_probability", 0.5)
        )

        score = int(fake * 100)

        if score >= 80:
            verdict = "Likely manipulated"
        elif score >= 60:
            verdict = "Suspicious"
        elif score >= 40:
            verdict = "Uncertain"
        else:
            verdict = "Likely authentic"

        return {
            "model": "local-fallback",
            "summary":
            f"The uploaded {media_type} was analyzed. "
            f"Verdict: {verdict}. "
            f"Detection score: {score}%."
        }

    # ------------------------------------------
    # SMART SHORT PROMPT
    # ------------------------------------------
    def build_prompt(
        self,
        result,
        media_type
    ):

        fake = round(
            float(
                result.get(
                    "fake_probability",
                    0.5
                )
            ) * 100
        )

        conf = round(
            float(
                result.get(
                    "confidence",
                    0.5
                )
            ) * 100
        )

        prompt = f"""
You are a deepfake analyst for an uploaded {media_type}.
Suspicion score: {fake}%
Confidence: {conf}%

Write one short paragraph that explains:
- what the {media_type} likely shows
- whether it seems real or fake
- the recommendation for the user
"""

        return prompt.strip()

    # ------------------------------------------
    # MAIN ENTRY
    # ------------------------------------------
    def summarize_detection(
        self,
        result,
        media_type,
        file_path=None
    ):

        prompt = self.build_prompt(
            result,
            media_type
        )

        text = None

        if self.provider == "gemini":
            text = self.ask_gemini(prompt)

        elif self.provider == "openai":
            text = self.ask_openai(prompt)

        if text:
            return {
                "model": self.model,
                "summary": text.strip()
            }

        return self.local_summary(
            result,
            media_type
        )