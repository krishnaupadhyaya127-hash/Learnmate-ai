from typing import Dict, Any, List

class SpeechService:
    def __init__(self):
        self.providers = {
            "browser_native": {
                "name": "Web Speech API (High performance, low-latency, client-side)",
                "status": "active",
                "supportedLocales": {
                    "kn": "kn-IN",
                    "hi": "hi-IN",
                    "te": "te-IN",
                    "en": "en-IN"
                }
            },
            "bhashini": {
                "name": "Bhashini Indian Language Speech Engine (API Abstracted)",
                "status": "configured_fallback",
                "supportedLocales": {"kn": "kn", "hi": "hi", "te": "te", "en": "en"}
            }
        }

    def get_speech_config(self, language: str) -> Dict[str, Any]:
        """Provides speech recognition and synthesis parameters for the client."""
        locale_map = {
            "kn": "kn-IN",
            "hi": "hi-IN",
            "te": "te-IN",
            "en": "en-IN"
        }
        locale = locale_map.get(language, "en-IN")

        voice_presets = {
            "kn-IN": {"lang": "kn-IN", "label": "Kannada (India)", "rate": 0.95, "pitch": 1.0},
            "hi-IN": {"lang": "hi-IN", "label": "Hindi (India)", "rate": 0.95, "pitch": 1.0},
            "te-IN": {"lang": "te-IN", "label": "Telugu (India)", "rate": 0.95, "pitch": 1.0},
            "en-IN": {"lang": "en-IN", "label": "Indian English", "rate": 1.0, "pitch": 1.0}
        }

        return {
            "locale": locale,
            "provider": "Web Speech API with Indian Accent Optimization",
            "voicePreset": voice_presets.get(locale, voice_presets["en-IN"]),
            "interimResults": True,
            "continuous": False
        }

    def analyze_audio_transcript(self, raw_transcript: str, language: str) -> Dict[str, Any]:
        """Validates transcribed speech and detects any ambiguity or mixed language."""
        words = raw_transcript.strip().split()
        is_mixed = False

        # Mixed language detection (e.g. Kannada words + English technical terms)
        english_technical_terms = ["law", "force", "acceleration", "mass", "derivative", "momentum", "physics", "math"]
        has_english_tech = any(w.lower() in english_technical_terms for w in words)
        if language in ["kn", "te", "hi"] and has_english_tech:
            is_mixed = True

        confidence_estimate = 0.92 if len(words) > 2 else 0.75
        needs_clarification = (len(words) <= 1)

        return {
            "rawTranscript": raw_transcript,
            "detectedLanguage": language,
            "isMixedLanguage": is_mixed,
            "confidence": confidence_estimate,
            "needsClarification": needs_clarification,
            "clarificationPrompt": "I heard a short phrase. Did you mean to ask about Newton's Laws or Derivatives?" if needs_clarification else None
        }

speech_service = SpeechService()
