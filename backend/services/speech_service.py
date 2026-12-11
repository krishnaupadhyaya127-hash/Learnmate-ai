import re
import io
from typing import Dict, Any, List, Optional

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False


class SpeechService:
    """
    Modular Multilingual Speech & Neural TTS Service.
    Uses Microsoft Neural Voices (edge-tts) for natural Kannada, Telugu, Hindi, and Indian English,
    with clean provider abstraction and client-side Web Speech API fallback.
    """

    def __init__(self):
        self.neural_voices = {
            "kn": {
                "female": "kn-IN-SapnaNeural",
                "male": "kn-IN-GaganNeural",
                "locale": "kn-IN",
                "default_rate": -5,
                "label": "Kannada Neural (Sapna / Gagan)"
            },
            "te": {
                "female": "te-IN-ShrutiNeural",
                "male": "te-IN-MohanNeural",
                "locale": "te-IN",
                "default_rate": -5,
                "label": "Telugu Neural (Shruti / Mohan)"
            },
            "hi": {
                "female": "hi-IN-SwaraNeural",
                "male": "hi-IN-MadhurNeural",
                "locale": "hi-IN",
                "default_rate": -3,
                "label": "Hindi Neural (Swara / Madhur)"
            },
            "en": {
                "female": "en-IN-NeerjaExpressiveNeural",
                "male": "en-IN-PrabhatNeural",
                "locale": "en-IN",
                "default_rate": 0,
                "label": "Indian English Neural (Neerja Expressive / Prabhat)"
            }
        }

        self.providers = {
            "neural_tts": {
                "name": "Edge Neural TTS (Natural Regional Voices)",
                "status": "active" if EDGE_TTS_AVAILABLE else "unavailable",
                "supportedLocales": {k: v["locale"] for k, v in self.neural_voices.items()}
            },
            "browser_native": {
                "name": "Web Speech API (Client-side fallback)",
                "status": "active",
                "supportedLocales": {k: v["locale"] for k, v in self.neural_voices.items()}
            }
        }

    def get_speech_config(self, language: str) -> Dict[str, Any]:
        """Provides speech recognition and synthesis parameters for the client."""
        cfg = self.neural_voices.get(language, self.neural_voices["en"])
        return {
            "locale": cfg["locale"],
            "provider": "Neural TTS (Edge Neural) with Web Speech Fallback",
            "neuralAvailable": EDGE_TTS_AVAILABLE,
            "voicePreset": {
                "lang": cfg["locale"],
                "voiceName": cfg["female"],
                "maleVoiceName": cfg["male"],
                "label": cfg["label"],
                "rate": 0.95 if language in ("kn", "te", "hi") else 1.0,
                "pitch": 1.0
            },
            "interimResults": True,
            "continuous": False
        }

    def clean_text_for_speech(self, raw_text: str) -> str:
        """Converts markdown and LaTeX math into natural, clear spoken phrasing."""
        text = raw_text or ""
        # Replace display math blocks with readable pauses
        text = re.sub(r'\$\$([\s\S]*?)\$\$', lambda m: self._math_to_spoken(m.group(1)), text)
        text = re.sub(r'\$([^\$]+)\$', lambda m: self._math_to_spoken(m.group(1)), text)
        # Strip markdown syntax
        text = re.sub(r'#+', '', text)
        text = re.sub(r'[*_`>~|]', ' ', text)
        # Remove emojis that sound awkward when read literally
        text = re.sub(r'[\U0001F300-\U0001FAFF\u2600-\u27BF]', '', text)
        # Normalize whitespace and add natural pauses at newlines
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        return ". ".join(lines)

    def _math_to_spoken(self, expr: str) -> str:
        s = expr.replace("\\cdot", " times ").replace("\\times", " times ")
        s = s.replace("\\implies", " implies ").replace("\\to", " approaches ")
        s = s.replace("\\frac", "").replace("\\text", "")
        s = re.sub(r'[{}\\]', ' ', s)
        s = re.sub(r'\s+', ' ', s).strip()
        return f" {s} " if len(s) < 60 else " mathematical equation "

    def split_into_sections(self, text: str, max_chars: int = 600) -> List[str]:
        """Splits lengthy explanations into natural sentence/section chunks for smooth playback."""
        cleaned = self.clean_text_for_speech(text)
        if not cleaned:
            return []
        sentences = re.split(r'(?<=[.!?।])\s+', cleaned)
        chunks: List[str] = []
        current = ""
        for sent in sentences:
            if len(current) + len(sent) + 1 <= max_chars:
                current = (current + " " + sent).strip()
            else:
                if current:
                    chunks.append(current)
                current = sent[:max_chars]
        if current:
            chunks.append(current)
        return chunks

    async def synthesize_speech(
        self,
        text: str,
        language: str = "en",
        speed: float = 1.0,
        voice_gender: str = "female"
    ) -> bytes:
        """Generates natural neural MP3 audio for Kannada, Telugu, Hindi, or English."""
        if not EDGE_TTS_AVAILABLE:
            raise RuntimeError("edge-tts is not installed")

        clean = self.clean_text_for_speech(text)[:2500]
        if not clean.strip():
            raise ValueError("No speakable text provided")

        lang_cfg = self.neural_voices.get(language, self.neural_voices["en"])
        voice = lang_cfg["male"] if voice_gender == "male" else lang_cfg["female"]

        # Convert speed multiplier (0.75..1.5) + language default rate to percentage string
        speed_clamped = max(0.7, min(1.5, float(speed or 1.0)))
        pct = int(round((speed_clamped - 1.0) * 100)) + lang_cfg["default_rate"]
        rate_str = f"{pct:+d}%"

        communicate = edge_tts.Communicate(clean, voice, rate=rate_str)
        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])
        return audio_buffer.getvalue()

    def analyze_audio_transcript(self, raw_transcript: str, language: str) -> Dict[str, Any]:
        """Validates transcribed speech and detects any ambiguity or mixed language."""
        words = raw_transcript.strip().split()
        english_technical_terms = ["law", "force", "acceleration", "mass", "derivative", "momentum", "physics", "math"]
        has_english_tech = any(w.lower() in english_technical_terms for w in words)
        is_mixed = language in ["kn", "te", "hi"] and has_english_tech

        confidence_estimate = 0.92 if len(words) > 2 else 0.75
        needs_clarification = (len(words) <= 1)

        return {
            "rawTranscript": raw_transcript,
            "detectedLanguage": language,
            "isMixedLanguage": is_mixed,
            "confidence": confidence_estimate,
            "needsClarification": needs_clarification,
            "clarificationPrompt": "I heard a short phrase. Did you mean to ask about your current lesson?" if needs_clarification else None
        }


speech_service = SpeechService()
