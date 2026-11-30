import json
import uuid
import re
import httpx
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from backend.config import GEMINI_API_KEY, GEMINI_MODEL
from backend.database import get_connection

class TeachBackService:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.model = GEMINI_MODEL

    def set_api_key(self, key: str):
        self.api_key = key

    def evaluate_explanation(
        self,
        user_id: str,
        topic: str,
        subject: str,
        student_explanation: str,
        input_language: str = "en"
    ) -> Dict[str, Any]:
        """Evaluates student's verbal/textual explanation with SEPARATE scores for conceptual understanding vs English fluency."""
        if bool(self.api_key and len(self.api_key.strip()) > 5):
            try:
                result = self._gemini_evaluate(topic, subject, student_explanation, input_language)
            except Exception:
                result = self._rule_based_evaluate(topic, subject, student_explanation, input_language)
        else:
            result = self._rule_based_evaluate(topic, subject, student_explanation, input_language)

        session_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        # Database persistence
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO teach_back_sessions (id, user_id, topic, subject, student_explanation, input_language, conceptual_score, fluency_score, feedback, key_points_covered, missing_points, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id,
            user_id,
            topic,
            subject,
            student_explanation,
            input_language,
            result["conceptualScore"],
            result["fluencyScore"],
            result["feedback"],
            json.dumps(result["keyPointsCovered"]),
            json.dumps(result["missingPoints"]),
            created_at
        ))
        conn.commit()
        conn.close()

        result["sessionId"] = session_id
        result["createdAt"] = created_at
        return result

    def _gemini_evaluate(self, topic: str, subject: str, text: str, language: str) -> Dict[str, Any]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        system_instruction = """You are LEARNMATE AI evaluating a student's 'Teach Me Back' explanation.
Motto: 'Learn Without Fear.'
CRITICAL RULE:
Evaluate SUBJECT UNDERSTANDING completely SEPARATELY from English grammar or vocabulary fluency!
If a student explains a concept accurately in broken English or regional phrasing, their conceptualScore must be HIGH (e.g. 85-95) while fluencyScore is scored independently (e.g. 60-70). Never penalize conceptual mastery for accent, grammar, or spelling.

Return a JSON object with:
- conceptualScore (integer 0-100): Depth of scientific/mathematical understanding, cause-effect logic, and correct principles.
- fluencyScore (integer 0-100): English or communication articulation clarity.
- feedback (string): Uplifting, encouraging feedback acknowledging the student's insight.
- keyPointsCovered (array of strings): Core concepts the student correctly expressed.
- missingPoints (array of strings): Constructive hints of things they can add next time.
- academicEnglishTip (string): How to express their exact thoughts in formal academic terminology.
"""
        prompt = f"Subject: {subject}\nTopic: {topic}\nInput Language: {language}\nStudent Explanation: {text}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": system_instruction}]},
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json"
            }
        }
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            raw = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(raw)

    def _rule_based_evaluate(self, topic: str, subject: str, text: str, language: str) -> Dict[str, Any]:
        words = text.lower().split()
        word_count = len(words)
        t_low = (topic + " " + text).lower()

        key_points_covered = []
        missing_points = []
        conceptual_score = 50
        fluency_score = 75

        # Topic specific conceptual checks
        if "newton" in t_low or "motion" in t_low or "force" in t_low:
            if any(w in t_low for w in ["force", "f=ma", "push", "pull", "ಬಲ"]):
                key_points_covered.append("Recognized force as the agent causing acceleration")
                conceptual_score += 15
            else:
                missing_points.append("Mention that unbalanced force causes change in velocity")

            if any(w in t_low for w in ["mass", "inertia", "heavy", "ದ್ರವ್ಯರಾಶಿ", "resistance"]):
                key_points_covered.append("Connected mass with resistance to motion (inertia)")
                conceptual_score += 15
            else:
                missing_points.append("Explain the role of mass: higher mass means lower acceleration for the same force")

            if any(w in t_low for w in ["reaction", "action", "opposite", "equal"]):
                key_points_covered.append("Captured the action-reaction symmetry")
                conceptual_score += 15
            else:
                missing_points.append("Mention that interaction forces act between two bodies simultaneously")

            if any(w in t_low for w in ["bus", "car", "cricket", "rocket", "ball", "walk"]):
                key_points_covered.append("Gave a concrete real-world application/example")
                conceptual_score += 10
        elif "derivative" in t_low or "calculus" in t_low:
            if any(w in t_low for w in ["slope", "tangent", "rate", "change", "speedometer"]):
                key_points_covered.append("Understood derivative as instantaneous rate of change / tangent slope")
                conceptual_score += 25
            if any(w in t_low for w in ["limit", "zero", "approach", "h->0", "delta"]):
                key_points_covered.append("Recognized the limit process as delta x shrinks to zero")
                conceptual_score += 20
            else:
                missing_points.append("Explain that the secant line becomes the tangent line in the limit as interval approaches zero")
        else:
            if word_count >= 15:
                key_points_covered.append("Formulated an active personal explanation of the concept")
                conceptual_score += 25
            if word_count >= 30:
                key_points_covered.append("Provided detailed reasoning with cause-and-effect")
                conceptual_score += 15
            missing_points.append("Try connecting the principle with an everyday physical analogy")

        conceptual_score = min(100, max(40, conceptual_score))
        if word_count < 10:
            fluency_score = 65
        elif word_count > 30:
            fluency_score = 88
        else:
            fluency_score = 78

        return {
            "conceptualScore": conceptual_score,
            "fluencyScore": fluency_score,
            "feedback": "Inspiring explanation! You clearly understand the core phenomenon. Explaining concepts in your own words is the ultimate hallmark of true mastery.",
            "keyPointsCovered": key_points_covered,
            "missingPoints": missing_points if missing_points else ["Continue practicing applying this to competitive exam questions!"],
            "academicEnglishTip": "In academic publications, you can phrase this as: 'According to classical dynamics, the acceleration of a body is directly governed by the net applied force and inversely related to its inertial mass.'"
        }

teach_back_service = TeachBackService()
