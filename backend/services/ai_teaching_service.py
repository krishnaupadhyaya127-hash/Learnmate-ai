import os
import re
import json
import uuid
import httpx
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from backend.config import GEMINI_API_KEY, GEMINI_MODEL, SUPPORTED_LANGUAGES, EXPLANATION_MODES
from backend.services.document_service import document_service
from backend.services.visual_service import visual_service
from backend.database import get_connection

class AITeachingService:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.model = GEMINI_MODEL

    def set_api_key(self, api_key: str):
        self.api_key = api_key

    def is_gemini_active(self) -> bool:
        return bool(self.api_key and len(self.api_key.strip()) > 5)

    def generate_lesson(
        self,
        topic: str,
        subject: str,
        academic_level: str,
        language: str = "en",
        explanation_mode: str = "simple",
        document_id: Optional[str] = None,
        user_id: str = "guest"
    ) -> Dict[str, Any]:
        """Generates a complete structured, encouraging lesson tailored specifically to the selected mode and language."""
        lang_info = SUPPORTED_LANGUAGES.get(language, SUPPORTED_LANGUAGES["en"])

        grounding_text = ""
        grounding_source = None
        if document_id:
            doc_meta = document_service.get_document(document_id, user_id=user_id)
            if not doc_meta:
                return {
                    "id": str(uuid.uuid4()),
                    "userId": user_id,
                    "documentId": document_id,
                    "topic": topic,
                    "subject": subject,
                    "academicLevel": academic_level,
                    "language": language,
                    "explanationMode": explanation_mode,
                    "title": "Document Not Found or Unauthorized",
                    "summary": "We could not access the requested document for your account.",
                    "content": "### ⚠️ Document Unavailable\nPlease upload your own study material or select a document from your personal library.",
                    "encouragement": "Upload any clear photo or PDF of your notes to get started!",
                    "checkQuestion": "",
                    "followUpSuggestions": [],
                    "visual": visual_service.detect_visual_concept(topic=topic, content="", subject=subject),
                    "provider": "pedagogical_engine",
                    "createdAt": datetime.now(timezone.utc).isoformat()
                }
            grounding_source = doc_meta["title"]
            # Always prefer the actual uploaded document's title if topic is generic
            if any(k in topic.lower() for k in ["uploaded material", "overview", "visual analysis"]) or not topic.strip():
                if doc_meta.get("title"):
                    topic = doc_meta["title"]
            grounding_text = document_service.search_grounding(document_id, topic, user_id=user_id)
            if subject in ("Subject", "Uploaded Notes", "General", ""):
                _, inferred_subj = document_service._infer_topic_and_subject_from_text(grounding_text, requested_title=topic)
                subject = inferred_subj

            if not grounding_text or len(grounding_text.strip()) < 15:
                return {
                    "id": str(uuid.uuid4()),
                    "userId": user_id,
                    "documentId": document_id,
                    "topic": topic,
                    "subject": subject,
                    "academicLevel": academic_level,
                    "language": language,
                    "explanationMode": explanation_mode,
                    "title": f"{topic} — Unreadable Content",
                    "summary": "Could not identify sufficient readable educational text in this upload.",
                    "content": "### ⚠️ Unable to Read Document Content\nWe could not extract clear educational text from this upload. Please upload a sharper, well-lit photograph or a text-readable PDF.",
                    "encouragement": "No worries! Upload a clearer page and we will explain it step by step.",
                    "checkQuestion": "",
                    "followUpSuggestions": [],
                    "visual": visual_service.detect_visual_concept(topic=topic, content="", subject=subject),
                    "provider": "pedagogical_engine",
                    "createdAt": datetime.now(timezone.utc).isoformat()
                }

        visual = visual_service.detect_visual_concept(topic=topic, content=grounding_text, subject=subject)

        provider_used = "gemini" if self.is_gemini_active() else "pedagogical_engine"

        if self.is_gemini_active():
            try:
                lesson_data = self._generate_with_gemini(
                    topic=topic,
                    subject=subject,
                    academic_level=academic_level,
                    language=lang_info["name"],
                    mode=explanation_mode,
                    grounding_text=grounding_text,
                    grounding_source=grounding_source
                )
            except Exception as e:
                provider_used = f"pedagogical_engine (Gemini fallback: {str(e)[:50]})"
                lesson_data = self._generate_with_pedagogical_engine(
                    topic=topic,
                    subject=subject,
                    academic_level=academic_level,
                    language_code=language,
                    mode=explanation_mode,
                    grounding_text=grounding_text,
                    grounding_source=grounding_source
                )
        else:
            lesson_data = self._generate_with_pedagogical_engine(
                topic=topic,
                subject=subject,
                academic_level=academic_level,
                language_code=language,
                mode=explanation_mode,
                grounding_text=grounding_text,
                grounding_source=grounding_source
            )

        lesson_id = str(uuid.uuid4())
        lesson_data["id"] = lesson_id
        lesson_data["userId"] = user_id
        lesson_data["documentId"] = document_id
        lesson_data["topic"] = topic
        lesson_data["subject"] = subject
        lesson_data["academicLevel"] = academic_level
        lesson_data["language"] = language
        lesson_data["explanationMode"] = explanation_mode
        lesson_data["visual"] = visual
        lesson_data["provider"] = provider_used
        lesson_data["createdAt"] = datetime.now(timezone.utc).isoformat()

        # Save to database
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO lessons (id, user_id, document_id, topic, subject, academic_level, language, explanation_mode, summary, content, visual_concept, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            lesson_id,
            user_id,
            document_id,
            topic,
            subject,
            academic_level,
            language,
            explanation_mode,
            lesson_data.get("summary", ""),
            lesson_data.get("content", ""),
            visual["id"],
            lesson_data["createdAt"]
        ))
        conn.commit()
        conn.close()

        return lesson_data

    def answer_doubt(
        self,
        lesson_id: str,
        question: str,
        language: str = "en",
        explanation_mode: str = "simple",
        user_id: str = "guest"
    ) -> Dict[str, Any]:
        """Supportive, fear-free doubt resolution with context from the lesson."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,))
        lesson = cursor.fetchone()
        conn.close()

        topic = lesson["topic"] if lesson else "Academic Concept"
        subject = lesson["subject"] if lesson else "General"
        lesson_content = lesson["content"] if lesson else ""

        provider_used = "gemini" if self.is_gemini_active() else "pedagogical_engine"

        if self.is_gemini_active():
            try:
                answer_text = self._gemini_answer_doubt(topic, question, lesson_content, language, explanation_mode)
            except Exception:
                answer_text = self._fallback_answer_doubt(topic, question, language, explanation_mode, lesson_content)
        else:
            answer_text = self._fallback_answer_doubt(topic, question, language, explanation_mode, lesson_content)

        # Record conversation
        conv_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO conversations (id, lesson_id, user_id, role, text, language, explanation_mode, created_at)
        VALUES (?, ?, ?, 'student', ?, ?, ?, ?)
        """, (str(uuid.uuid4()), lesson_id, user_id, question, language, explanation_mode, created_at))
        cursor.execute("""
        INSERT INTO conversations (id, lesson_id, user_id, role, text, language, explanation_mode, created_at)
        VALUES (?, ?, ?, 'assistant', ?, ?, ?, ?)
        """, (conv_id, lesson_id, user_id, answer_text, language, explanation_mode, created_at))
        conn.commit()
        conn.close()

        return {
            "id": conv_id,
            "role": "assistant",
            "text": answer_text,
            "language": language,
            "provider": provider_used,
            "createdAt": created_at
        }

    def _get_mode_prompt_instruction(self, mode: str) -> str:
        instructions = {
            "simple": "CRITICAL MODE REQUIREMENT: 'Simple Explanation'. Use friendly, beginner-friendly, conversational words without intimidating terminology. Focus on pure conceptual intuition and basic mental models.",
            "detailed": "CRITICAL MODE REQUIREMENT: 'Detailed Explanation'. Provide an in-depth, step-by-step comprehensive masterclass covering historical background, deep theoretical breakdown, boundary limits, and nuanced points.",
            "realworld": "CRITICAL MODE REQUIREMENT: 'Real-World Examples'. Center the entire lesson around 3-4 relatable everyday Indian situations (e.g. BMTC buses, cricket catches, ISRO rocket launches, cycling, everyday friction). Explain through vivid scenarios.",
            "technical": "CRITICAL MODE REQUIREMENT: 'Technical & Definitions'. Use formal scientific definitions, strict academic terminology, exact ISO/SI units, vector notation, dimensional formulas, and precise rigorous mathematical descriptions.",
            "exam": "CRITICAL MODE REQUIREMENT: 'Exam Preparation'. Format strictly as a high-scoring board/university answer: 1-mark formal statement in blockquote, labeled diagram notes, 3 marked bullet points, and common traps that lose marks in exams.",
            "mathematical": "CRITICAL MODE REQUIREMENT: 'Mathematical & Derivations'. Dedicate the explanation to rigorous step-by-step calculus/algebraic derivations, formulas, variable meanings, and a worked numerical problem with given, formula, and step-by-step calculation."
        }
        return instructions.get(mode, instructions["simple"])

    def _generate_with_gemini(
        self, topic: str, subject: str, academic_level: str,
        language: str, mode: str, grounding_text: str, grounding_source: Optional[str]
    ) -> Dict[str, Any]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        mode_instruction = self._get_mode_prompt_instruction(mode)

        system_instruction = f"""You are LEARNMATE AI, a personal, empathetic, world-class educator for Indian students.
Our central motto is: 'LEARN WITHOUT FEAR. Your language. Your pace. Your understanding.'
Rules:
1. Explain in {language}.
2. Mode requested: {mode}. {mode_instruction}
3. Tone: Warm, encouraging, never patronizing. Praise curiosity.
4. Grounding: If reference text is provided, stay grounded in it and cite '{grounding_source}'.
5. Return JSON with keys:
   - title: short inspiring title reflecting the mode
   - summary: 2 sentence recap
   - content: rich markdown explanation with LaTeX formulas if math/science, clear headings, bullet points
   - encouragement: a supportive concluding remark
   - checkQuestion: a quick check-for-understanding question in {language}
   - followUpSuggestions: 3 intuitive follow-up questions in {language}
"""
        prompt = f"Topic: {topic}\nSubject: {subject}\nAcademic Level: {academic_level}\nMode: {mode}\nLanguage: {language}\nReference Material:\n{grounding_text}"

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": system_instruction}]},
            "generationConfig": {
                "temperature": 0.4,
                "responseMimeType": "application/json"
            }
        }
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)

    def _generate_with_pedagogical_engine(
        self, topic: str, subject: str, academic_level: str,
        language_code: str, mode: str, grounding_text: str, grounding_source: Optional[str]
    ) -> Dict[str, Any]:
        """Authentic, highly distinct lessons for each specific mode and language."""

        # =================== PRIORITY: USE GROUNDING OR TOPIC KNOWLEDGE ===================
        # If we have actual grounding text from an uploaded document, USE IT
        if grounding_text and len(grounding_text.strip()) > 80:
            return self._generate_from_document_content(
                topic=topic,
                subject=subject,
                language_code=language_code,
                mode=mode,
                grounding_text=grounding_text,
                grounding_source=grounding_source
            )

        # If no grounding document is attached, check if topic is an engineering/science concept other than Newton's laws
        t_low = topic.lower()
        if any(k in t_low for k in ["sepm", "engineering research", "descriptive", "analytical", "qualitative", "quantitative"]):
            sepm_grounding = """### Types of Engineering Research (SEPM)
1. Descriptive Research vs. Analytical Research:
- Descriptive research presents facts about an existing system as it currently operates (surveys, monitoring).
- Analytical research uses collected data to perform critical evaluations, causal analysis, and hypothesis testing.
2. Applied Research vs. Fundamental Research:
- Applied research solves immediate practical engineering and software problems.
- Fundamental research formulates novel theoretical models and mathematical paradigms.
3. Quantitative Research vs. Qualitative Research:
- Quantitative research relies on numerical benchmarks, latencies, defect metrics, and statistics.
- Qualitative research explores human developer experiences, usability, and architecture reviews."""
            return self._generate_from_document_content(
                topic=topic,
                subject="Software Engineering / SEPM",
                language_code=language_code,
                mode=mode,
                grounding_text=sepm_grounding,
                grounding_source="SEPM Curriculum Reference"
            )
        elif any(k in t_low for k in ["dfa", "automata", "table filling", "myhill"]):
            dfa_grounding = """### DFA Minimization (Table Filling Method)
Two states p, q are equivalent if no string w in Sigma* distinguishes them.
Base Step: Mark pairs where one state is accepting and the other is non-accepting.
Inductive Step: For unmarked pair (p, q), if transitions on symbol 'a' lead to marked pair, mark (p, q).
Repeat until no new pairs are marked. Merge unmarked states into minimal DFA."""
            return self._generate_from_document_content(
                topic=topic,
                subject="Computer Science / Theory of Computation",
                language_code=language_code,
                mode=mode,
                grounding_text=dfa_grounding,
                grounding_source="Automata Theory Reference"
            )
        # ================================================================================

        is_kannada = (language_code == "kn")
        is_hindi = (language_code == "hi")
        is_telugu = (language_code == "te")

        # ================= KANNADA MODE HANDLERS =================
        if is_kannada:
            if mode == "simple":
                title = f"{topic} — ಸರಳ ಪರಿಚಯ (Simple Explanation)"
                summary = "ಯಾವುದೇ ಗೊಂದಲವಿಲ್ಲದೆ, ಸರಳ ಭಾಷೆಯಲ್ಲಿ ಈ ಪರಿಕಲ್ಪನೆಯ ಮೂಲ ತಿರುಳನ್ನು ಅರ್ಥಮಾಡಿಕೊಳ್ಳೋಣ."
                content = f"""### 🌱 ಸರಳವಾಗಿ ಕಲಿಯೋಣ (Intuition First)
ಭೌತಶಾಸ್ತ್ರ ಕಷ್ಟದ ವಿಷಯವಲ್ಲ! ಸೂತ್ರಗಳನ್ನು ನೆನಪಿಟ್ಟುಕೊಳ್ಳುವ ಮೊದಲು ಅದರ ಹಿಂದಿರುವ ಸುಲಭವಾದ ತತ್ವವನ್ನು ಗ್ರಹಿಸೋಣ.

### ಪ್ರಮುಖ ತತ್ವ
- **ಬಲ (Force):** ಯಾವುದೇ ವಸ್ತುವನ್ನು ತಳ್ಳುವುದು ಅಥವಾ ಎಳೆಯುವುದು.
- **ದ್ರವ್ಯರಾಶಿ (Mass):** ವಸ್ತುವಿನ ತೂಕ/ತನ್ನಲ್ಲಿರುವ ದ್ರವ್ಯದ ಪ್ರಮಾಣ.
- **ವೇಗೋತ್ಕರ್ಷ (Acceleration):** ವಸ್ತು ಎಷ್ಟು ವೇಗವಾಗಿ ತನ್ನ ವೇಗವನ್ನು ಬದಲಾಯಿಸುತ್ತದೆ ಎಂಬುದು.

> **ಸರಳ ನಿಯಮ:** ಒಂದು ಲಘುವಾದ ವಸ್ತು ಮತ್ತು ಭಾರವಾದ ವಸ್ತುವನ್ನು ಕಲ್ಪಿಸಿಕೊಳ್ಳಿ. ಲಘುವಾದ ವಸ್ತುವನ್ನು ತಳ್ಳುವುದು ಸುಲಭ, ಆದರೆ ಭಾರವಾದ ವಸ್ತುವನ್ನು ವೇಗವಾಗಿ ಚಲಿಸಲು ಹೆಚ್ಚಿನ ಬಲ ಬೇಕು!

$$F = m \\cdot a$$"""
                check_q = "ಒಂದು ಖಾಲಿ ತಳ್ಳುಗಾಡಿ ಮತ್ತು ತುಂಬಿದ ತಳ್ಳುಗಾಡಿ — ಯಾವುದನ್ನು ತಳ್ಳಲು ಹೆಚ್ಚು ಬಲ ಬೇಕು?"
                suggestions = ["ದಿನನಿತ್ಯದ ನೈಜ ಉದಾಹರಣೆಗಳನ್ನು ತೋರಿಸಿ", "ಪರೀಕ್ಷೆಯಲ್ಲಿ ಇದನ್ನು ಹೇಗೆ ಬರೆಯಬೇಕು?"]

            elif mode == "realworld":
                title = f"{topic} — ದಿನನಿತ್ಯದ ನೈಜ ಉದಾಹರಣೆಗಳು (Real-World Examples)"
                summary = "ನಮ್ಮ ಸುತ್ತಮುತ್ತಲಿನ ದಿನನಿತ್ಯದ ನೈಜ ಸನ್ನಿವೇಶಗಳ ಮೂಲಕ ವಿಜ್ಞಾನವನ್ನು ನೇರವಾಗಿ ಅನುಭವಿಸಿ."
                content = f"""### 🌍 ದಿನನಿತ್ಯದ ಜೀವನದಲ್ಲಿ ಈ ತತ್ವ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ?

### 1. BMTC ಬಸ್ಸಿನಲ್ಲಿ ಪ್ರಯಾಣಿಸುವಾಗ
ನೀವು ಬೆಂಗಳೂರಿನ BMTC ಬಸ್ಸಿನಲ್ಲಿ ನಿಂತಿರುವಾಗ, ಚಾಲಕ ಒಮ್ಮೆಲೆ ಬ್ರೇಕ್ ಹಾಕಿದರೆ ನಿಮ್ಮ ದೇಹ ಮುಂದಕ್ಕೆ ಬಾಗುತ್ತದೆ.
- **ಏಕೆ ಹೀಗಾಗುತ್ತದೆ?** ನಿಮ್ಮ ದೇಹವು ಬಸ್ಸಿನ ವೇಗದಲ್ಲೇ ಚಲಿಸುತ್ತಿರುತ್ತದೆ. ಬ್ರೇಕ್ ಬಸ್ಸನ್ನು ನಿಲ್ಲಿಸಿದರೂ ನಿಮ್ಮ ದೇಹ ಚಲನೆಯಲ್ಲೇ ಇರಲು ಬಯಸುತ್ತದೆ! ಇದನ್ನು **ಜಡತ್ವ (Inertia)** ಎನ್ನುತ್ತಾರೆ.

### 2. ಕ್ರಿಕೆಟ್ ಮೈದಾನದಲ್ಲಿ ಕ್ಯಾಚ್ ಹಿಡಿಯುವುದು
ವಿರಾಟ್ ಕೊಹ್ಲಿ ಅಥವಾ ಯಾವುದೇ ಫೀಲ್ಡರ್ ವೇಗವಾಗಿ ಬರುವ ಕ್ರಿಕೆಟ್ ಚೆಂಡನ್ನು ಹಿಡಿಯುವಾಗ ಕೈಗಳನ್ನು ಹಿಂದಕ್ಕೆ ಎಳೆಯುತ್ತಾರೆ.
- **ವೈಜ್ಞಾನಿಕ ಕಾರಣ:** ಚೆಂಡಿನ ವೇಗವನ್ನು ಶೂನ್ಯಕ್ಕೆ ಇಳಿಸಲು ಕಾಲಾವಧಿಯನ್ನು ($\\Delta t$) ಹೆಚ್ಚಿಸಿದರೆ, ಕೈ ಮೇಲೆ ಬೀಳುವ ಆಘಾತ ಬಲ ($F = \\Delta p / \\Delta t$) ಗಣನೀಯವಾಗಿ ಕಡಿಮೆಯಾಗಿ ಕೈಗೆ ನೋವಾಗುವುದಿಲ್ಲ!

### 3. ರಾಕೆಟ್ ಉಡಾವಣೆ (ISRO ಶ್ರೀಹರಿಕೋಟಾ)
ರಾಕೆಟ್ ಎಂಜಿನ್‌ನಿಂದ ಕೆಳಮುಖವಾಗಿ ಅತಿವೇಗದ ಅನಿಲಗಳು ಹೊರಬರುತ್ತವೆ (ಕ್ರಿಯೆ). ಇದು ರಾಕೆಟ್‌ನ್ನು ಭೂಮಿಯ ಗುರುತ್ವಾಕರ್ಷಣೆಯನ್ನು ಮೀರಿ ಮೇಲಕ್ಕೆ ತಳ್ಳುತ್ತದೆ (ಸಮನಾದ ಪ್ರತಿಕ್ರಿಯೆ)!"""
                check_q = "ಕ್ಯಾಚ್ ಹಿಡಿಯುವಾಗ ಕೈಗಳನ್ನು ಹಿಂದಕ್ಕೆ ಎಳೆಯದಿದ್ದರೆ ಏನಾಗುತ್ತದೆ?"
                suggestions = ["ಇದರ ಗಣಿತೀಯ ಸೂತ್ರಗಳನ್ನು ನೋಡಿ", "ತಾಂತ್ರಿಕ ವ್ಯಾಖ್ಯಾನವನ್ನು ವಿವರಿಸಿ"]

            elif mode == "technical":
                title = f"{topic} — ತಾಂತ್ರಿಕ ವ್ಯಾಖ್ಯಾನಗಳು (Technical & Formal Definitions)"
                summary = "ಅಧಿಕೃತ ವೈಜ್ಞಾನಿಕ ಪರಿಭಾಷೆ, SI ಮಾನಗಳು ಮತ್ತು ನಿಖರ ವ್ಯಾಖ್ಯಾನಗಳು."
                content = f"""### 📐 ಅಧಿಕೃತ ವೈಜ್ಞಾನಿಕ ಪರಿಭಾಷೆ ಹಾಗೂ ವ್ಯಾಖ್ಯಾನಗಳು

### 1. ಸಂವೇಗ (Linear Momentum $\\vec{{p}}$)
ವಸ್ತುವಿನ ದ್ರವ್ಯರಾಶಿ ($m$) ಮತ್ತು ವೇಗದ ($\\vec{{v}}$) ಗುಣಲಬ್ಧವನ್ನು ರೇಖೀಯ ಸಂವೇಗ ಎನ್ನುತ್ತಾರೆ.
$$\\vec{{p}} = m \\cdot \\vec{{v}}$$
- **SI ಮಾನ:** $\\text{{kg}}\\cdot\\text{{m/s}}$
- **ಆಯಾಮ ಸೂತ್ರ:** $[M L T^{{-1}}]$

### 2. ಎರಡನೇ ನಿಯಮದ ನಿಖರ ವ್ಯಾಖ್ಯಾನ
> *"ವಸ್ತುವಿನ ರೇಖೀಯ ಸಂವೇಗದ ಬದಲಾವಣೆಯ ದರವು ಅದರ ಮೇಲೆ ಪ್ರಯೋಗಿಸಲಾದ ಬಾಹ್ಯ ಅಸಮತೋಲಿತ ಬಲಕ್ಕೆ ನೇರ ಅನುಪಾತದಲ್ಲಿರುತ್ತದೆ ಮತ್ತು ಬಲವು ಪ್ರಯೋಗವಾಗುವ ದಿಕ್ಕಿನಲ್ಲೇ ಸಂಭವಿಸುತ್ತದೆ."*

$$\\vec{{F}}_{{\\text{{net}}}} = \\frac{{d\\vec{{p}}}}{{dt}} = m\\frac{{d\\vec{{v}}}}{{dt}} = m \\cdot \\vec{{a}}$$

### 3. ಜಡತ್ವ ನಿರ್ದೇಶಾಂಕ ವ್ಯವಸ್ಥೆ (Inertial Frames of Reference)
ನ್ಯೂಟನ್‌ನ ನಿಯಮಗಳು ಕೇವಲ ವೇಗೋತ್ಕರ್ಷ ರಹಿತ (ಏಕರೂಪದ ಚಲನೆ ಅಥವಾ ವಿಶ್ರಾಂತಿ ಸ್ಥಿತಿಯಲ್ಲಿರುವ) ಜಡತ್ವ ನಿರ್ದೇಶಾಂಕ ಚೌಕಟ್ಟುಗಳಲ್ಲಿ ಮಾತ್ರ ಅನ್ವಯವಾಗುತ್ತವೆ."""
                check_q = "ಬಲದ ಆಯಾಮ ಸೂತ್ರ (Dimensional Formula) ಏನು?"
                suggestions = ["ಪರೀಕ್ಷೆಯಲ್ಲಿ ಪೂರ್ಣ ಅಂಕ ಪಡೆಯಲು ಉತ್ತರ ರೂಪರೇಷೆ ತೋರಿಸಿ", "ಗಣಿತೀಯ ಸಾಧನೆಯನ್ನು ತೋರಿಸಿ"]

            elif mode == "exam":
                title = f"{topic} — ಪರೀಕ್ಷಾ ತಯಾರಿ ರೂಪರೇಷೆ (Exam Preparation)"
                summary = "ಬೋರ್ಡ್ ಮತ್ತು ಸ್ಪರ್ಧಾತ್ಮಕ ಪರೀಕ್ಷೆಗಳಲ್ಲಿ ಪೂರ್ಣ ಅಂಕಗಳನ್ನು ಗಳಿಸಲು ಮಾದರಿ ಉತ್ತರ."
                content = f"""### 📝 ಪರೀಕ್ಷೆಯಲ್ಲಿ 5 ಅಂಕಗಳ ಪ್ರಶ್ನೆಗೆ ಮಾದರಿ ಉತ್ತರ

### 1. ನಿಯಮದ ಅಧಿಕೃತ ಹೇಳಿಕೆ (1 ಅಂಕ)
> *"ಯಾವುದೇ ವಸ್ತುವಿನ ಸಂವೇಗ ಬದಲಾವಣೆಯ ದರವು ಪ್ರಯೋಗಿಸಲಾದ ಬಲಕ್ಕೆ ನೇರ ಅನುಪಾತದಲ್ಲಿರುತ್ತದೆ."*

### 2. ಗಣಿತೀಯ ಸಾಧನೆ (2 ಅಂಕಗಳು)
- ಸಂವೇಗ: $p = m \\cdot v$
- ಬದಲಾವಣೆಯ ದರ:
$$\\frac{{dp}}{{dt}} = \\frac{{d(mv)}}{{dt}} = m\\frac{{dv}}{{dt}}$$
- ಆದರೆ ವೇಗೋತ್ಕರ್ಷ $a = \\frac{{dv}}{{dt}}$
$$\\therefore F = m \\cdot a$$

### 3. ರೇಖಾಚಿತ್ರದ ಅಗತ್ಯತೆಗಳು (1 ಅಂಕ)
ಪರೀಕ್ಷಾ ಹಾಳೆಯಲ್ಲಿ ಕಡ್ಡಾಯವಾಗಿ ಪೆನ್ಸಿಲ್‌ನಿಂದ ಪೆಟ್ಟಿಗೆಯೊಳಗೆ ಬಲದ ಸದಿಶ ಬಾಣದ ಗುರುತಿನೊಂದಿಗೆ ($F$) ದ್ರವ್ಯರಾಶಿಯ ($m$) ಚಲನೆಯನ್ನು ತೋರಿಸಬೇಕು.

### 4. ಪರೀಕ್ಷೆಯಲ್ಲಿ ವಿದ್ಯಾರ್ಥಿಗಳು ಮಾಡುವ ಸಾಮಾನ್ಯ ತಪ್ಪುಗಳು (Pitfalls)
- ❌ **ತಪ್ಪು:** ಕೇವಲ $F = ma$ ಎಂದು ಬರೆದು ಬಿಡುವುದು.
- ✅ **ಸರಿ:** ಯಾವಾಗಲೂ 'ದ್ರವ್ಯರಾಶಿ ಸ್ಥಿರವಾಗಿದ್ದಾಗ ಮಾತ್ರ' (assuming constant mass) ಎಂದು ಸ್ಪಷ್ಟವಾಗಿ ನಮೂದಿಸಬೇಕು!"""
                check_q = "ಪರೀಕ್ಷೆಯಲ್ಲಿ ಸೂತ್ರ ಬರೆಯುವಾಗ ಯಾವ ಷರತ್ತನ್ನು ಕಡ್ಡಾಯವಾಗಿ ಉಲ್ಲೇಖಿಸಬೇಕು?"
                suggestions = ["ಕ್ಯಾಲ್ಕುಲಸ್ ಹಂತಗಳನ್ನು ವಿವರವಾಗಿ ಸಾಧಿಸಿ", "ಸರಳ ಉದಾಹರಣೆಗಳನ್ನು ತೋರಿಸಿ"]

            elif mode == "mathematical":
                title = f"{topic} — ಗಣಿತೀಯ ಸಾಧನೆ ಹಾಗೂ ಲೆಕ್ಕಗಳು (Mathematical Derivations)"
                summary = "ಹಂತ ಹಂತದ ಗಣಿತೀಯ ಸಾಧನೆ, ಕಲನಶಾಸ್ತ್ರ (Calculus) ಮತ್ತು ಸಂಖ್ಯಾತ್ಮಕ ಲೆಕ್ಕಗಳು."
                content = f"""### ∑ ಹಂತ ಹಂತದ ಗಣಿತೀಯ ಸಾಧನೆ (Step-by-Step Derivation)

### ಹಂತ 1: ಸಂವೇಗದ ವ್ಯಾಖ್ಯಾನದಿಂದ
$$\\vec{{p}} = m \\cdot \\vec{{v}}$$

### ಹಂತ 2: ಕಾಲದ ($t$) ಆಧಾರದ ಮೇಲೆ ಅವಕಲನ (Differentiation)
$$\\vec{{F}} = \\frac{{d\\vec{{p}}}}{{dt}} = \\frac{{d(m\\vec{{v}})}}{{dt}}$$

ಗುಣಲಬ್ಧ ನಿಯಮವನ್ನು (Product Rule) ಅನ್ವಯಿಸಿದಾಗ:
$$\\vec{{F}} = m\\frac{{d\\vec{{v}}}}{{dt}} + \\vec{{v}}\\frac{{dm}}{{dt}}$$

### ಹಂತ 3: ಸ್ಥಿರ ದ್ರವ್ಯರಾಶಿಯ ಸನ್ನಿವೇಶದಲ್ಲಿ
ಶಾಸ್ತ್ರೀಯ ಭೌತಶಾಸ್ತ್ರದಲ್ಲಿ ದ್ರವ್ಯರಾಶಿ ಸ್ಥಿರವಾಗಿರುತ್ತದೆ ($\\frac{{dm}}{{dt}} = 0$).
ಆದ್ದರಿಂದ:
$$\\vec{{F}} = m \\cdot \\vec{{a}} \\quad \\left(\\because \\vec{{a}} = \\frac{{d\\vec{{v}}}}{{dt}}\\right)$$

### 🔢 ಸಂಖ್ಯಾತ್ಮಕ ಉದಾಹರಣೆ (Worked Numerical Example)
- **ದತ್ತಾಂಶ:** ದ್ರವ್ಯರಾಶಿ $m = 5\\text{{ kg}}$, ಪ್ರಯೋಗಿಸಲಾದ ಬಲ $F = 25\\text{{ N}}$.
- **ಕಂಡುಹಿಡಿಯಬೇಕಾದುದು:** ವೇಗೋತ್ಕರ್ಷ $a$.
- **ಪರಿಹಾರ:**
$$a = \\frac{{F}}{{m}} = \\frac{{25\\text{{ N}}}}{{5\\text{{ kg}}}} = 5\\text{{ m/s}}^2$$"""
                check_q = "ದ್ರವ್ಯರಾಶಿಯು ಕಾಲದೊಂದಿಗೆ ಬದಲಾಗುವ ವ್ಯವಸ್ಥೆಗೆ ಉದಾಹರಣೆ ಯಾವುದು?"
                suggestions = ["ರಾಕೆಟ್ ಚಲನೆಯಲ್ಲಿ dm/dt ಹೇಗೆ ಅನ್ವಯವಾಗುತ್ತದೆ?", "ಪರೀಕ್ಷಾ ಮಾದರಿ ಉತ್ತರವನ್ನು ತೋರಿಸಿ"]

            else: # Detailed
                title = f"{topic} — ಸಮಗ್ರ ವಿವರಣೆ (Detailed Masterclass)"
                summary = "ಮೂಲಭೂತ ತತ್ವಗಳಿಂದ ಹಿಡಿದು ಗರಿಷ್ಠ ಮಟ್ಟದವರೆಗಿನ ಸಂಪೂರ್ಣ ಪರಿಕಲ್ಪನಾತ್ಮಕ ವಿವರಣೆ."
                content = f"""### 🔍 ಸಮಗ್ರ ಪರಿಕಲ್ಪನಾತ್ಮಕ ಅಧ್ಯಯನ ({topic})

### 1. ಐತಿಹಾಸಿಕ ಹಿನ್ನೆಲೆ (Galileo to Newton)
ಅರಿಸ್ಟಾಟಲ್ ಚಲನೆಯಲ್ಲಿರಲು ನಿರಂತರ ಬಲ ಬೇಕೆಂದು ನಂಬಿದ್ದರು. ಆದರೆ ಗೆಲಿಲಿಯೋ ಘರ್ಷಣೆ ಇಲ್ಲದಿದ್ದರೆ ವಸ್ತು ಶಾಶ್ವತವಾಗಿ ಚಲಿಸುತ್ತದೆ ಎಂದು ಸಾಬೀತುಪಡಿಸಿದರು.

### 2. ಮೂರು ನಿಯಮಗಳ ಆಂತರಿಕ ಸಂಬಂಧ
- ಮೊದಲ ನಿಯಮವು ಬಲದ ಗುಣಾತ್ಮಕ ವ್ಯಾಖ್ಯಾನವನ್ನು (Qualitative definition) ನೀಡುತ್ತದೆ.
- ಎರಡನೇ ನಿಯಮವು ಬಲದ ಪ್ರಮಾಣಾತ್ಮಕ ಅಳತೆಯನ್ನು (Quantitative measurement: $F=ma$) ನೀಡುತ್ತದೆ.
- ಮೂರನೇ ನಿಯಮವು ಬಲದ ಪರಸ್ಪರ ಕ್ರಿಯೆಯ ಲಕ್ಷಣವನ್ನು ($F_{{AB}} = -F_{{BA}}$) ವಿವರಿಸುತ್ತದೆ.

### 3. ಸಂರಕ್ಷಣಾ ತತ್ವಗಳು (Conservation Laws)
ಬಾಹ್ಯ ಬಲವಿಲ್ಲದಿದ್ದಾಗ ($F = 0$), ಸಂವೇಗವು ಸಂರಕ್ಷಿಸಲ್ಪಡುತ್ತದೆ."""
                check_q = "ನ್ಯೂಟನ್‌ನ ಮೊದಲ ಮತ್ತು ಎರಡನೇ ನಿಯಮಗಳ ನಡುವಿನ ವ್ಯತ್ಯಾಸವೇನು?"
                suggestions = ["ದಿನನಿತ್ಯದ ನೈಜ ಉದಾಹರಣೆಗಳನ್ನು ತೋರಿಸಿ", "ಗಣಿತೀಯ ಸಾಧನೆಯನ್ನು ನೋಡಿ"]

            encouragement = "ಅತ್ಯುತ್ತಮ ಆಸಕ್ತಿ! ಯಾವುದೇ ಸಂದೇಹವಿದ್ದರೂ ಮುಕ್ತವಾಗಿ ಕೇಳಿ."
            return {
                "title": title,
                "summary": summary,
                "content": content,
                "encouragement": encouragement,
                "checkQuestion": check_q,
                "followUpSuggestions": suggestions
            }

        # ================= ENGLISH & GENERAL MODE HANDLERS =================
        if mode == "simple":
            title = f"{topic} — Simple Intuition"
            summary = "Understand the core concept easily through intuitive thinking, zero intimidating jargon."
            content = f"""### 🌱 Simple Concept Without Fear
Before worrying about mathematical formulas, let's understand the simple intuition behind {topic}.

### The Basic Idea
Think about pushing things in everyday life:
- If you push a light, empty shopping cart, it speeds up effortlessly.
- If you push a heavy truck full of bricks with the exact same effort, it barely budges!

### Why?
Because heavier objects have greater natural resistance to changes in their motion.
> **The Big Rule:** 
> Force = (How heavy something is) × (How quickly it speeds up)

$$F = m \\cdot a$$

It's that simple! Force is just the push or pull that changes an object's speed or direction."""
            check_q = "If you double your push on a light cart, does it speed up faster or slower?"
            suggestions = ["Show me real-world examples", "Show the mathematical derivation"]

        elif mode == "realworld":
            title = f"{topic} — Real-World Situations & Analogies"
            summary = "See how this scientific law governs the everyday world around you in relatable scenarios."
            content = f"""### 🌍 Real-World Scenarios in Action

### 1. Standing in a Moving Bus
When you ride a bus and the driver slams the brakes, your body immediately lunges forward!
- **Why?** Your body was moving at 40 km/h with the bus. The brakes stopped the bus, but no force acted on your upper body yet, so you kept moving forward!

### 2. Catching a Fast Cricket Ball
Watch any fielder catch a fast, heavy leather cricket ball: they always pull their hands backward.
- **The Science:** By extending the catch time ($\\Delta t$), the impact force ($F = \\Delta p / \\Delta t$) is reduced dramatically, preventing injury to the fingers!

### 3. Space Rocket Launch (ISRO Sriharikota)
A rocket burns propellant and blasts tonnes of hot exhaust gas downward at hyper-speed (Action). The escaping gas pushes the massive rocket upward into orbit (Reaction)!"""
            check_q = "Why does catching a tennis ball hurt less than catching a leather cricket ball at the same speed?"
            suggestions = ["Show the formal exam answer format", "Show the mathematical formulas"]

        elif mode == "technical":
            title = f"{topic} — Technical Definitions & Terminology"
            summary = "Precise academic terminology, SI units, vector relations, and formal dimensional analysis."
            content = f"""### 📐 Formal Academic Specifications & Definitions

### 1. Linear Momentum ($\\vec{{p}}$)
Defined as the product of an object's invariant rest mass $m$ and its instantaneous velocity vector $\\vec{{v}}$:
$$\\vec{{p}} = m \\cdot \\vec{{v}}$$
- **SI Unit:** $\\text{{kg}}\\cdot\\text{{m/s}}$
- **Dimensional Formula:** $[M^1 L^1 T^{{-1}}]$

### 2. Formal Differential Statement of the Law
> *"The time rate of change of linear momentum of a body is directly proportional to the applied net unbalanced external force and takes place along the vector direction of the force."*

$$\\vec{{F}}_{{\\text{{net}}}} = \\frac{{d\\vec{{p}}}}{{dt}} = \\frac{{d(m\\vec{{v}})}}{{dt}}$$

For constant mass invariant systems ($dm/dt = 0$):
$$\\vec{{F}}_{{\\text{{net}}}} = m \\cdot \\vec{{a}} \\quad \\left(\\text{{where }} \\vec{{a}} = \\frac{{d\\vec{{v}}}}{{dt}}\\right)$$

### 3. Inertial Frame of Reference
Valid strictly in non-accelerating frames of reference. In non-inertial rotating or accelerating frames, fictitious pseudo-forces (e.g. centrifugal, Coriolis) must be introduced."""
            check_q = "What is the dimensional formula of Force in standard base units?"
            suggestions = ["How do I write this for 5 marks in an exam?", "Show the calculus derivation"]

        elif mode == "exam":
            title = f"{topic} — Exam Preparation & Scoring Guide"
            summary = "High-scoring answer format tailored for maximum marks in board and university examinations."
            content = f"""### 📝 Exam-Ready Model Answer Format (5 Marks)

### 1. Statement / Definition (1 Mark)
Underline the statement and put it in quotation marks:
> *"The rate of change of linear momentum of a body is directly proportional to the applied net force and occurs in the direction of the force."*

### 2. Mathematical Derivation (2 Marks)
- By definition: $\\vec{{p}} = m\\vec{{v}}$
- According to the law:
$$F \\propto \\frac{{dp}}{{dt}} \\implies F = k \\cdot \\frac{{d(mv)}}{{dt}}$$
- In SI units, constant $k = 1$. Assuming mass $m$ is constant:
$$F = m \\cdot \\frac{{dv}}{{dt}} = m \\cdot a$$
- State SI Unit: **Newton (N)**, where $1\\text{{ N}} = 1\\text{{ kg}}\\cdot\\text{{m/s}}^2$.

### 3. Labeled Diagram Box (1 Mark)
Draw a clean dynamics box in pencil showing:
- Applied force vector arrow $\\vec{{F}}$
- Normal reaction $\\vec{{N}}$ and gravitational force $m\\vec{{g}}$
- Acceleration vector arrow $\\vec{{a}}$

### 4. Common Examination Pitfalls to Avoid (Save Marks!)
- ⚠️ Forgetting to write the assumption: *"Assuming mass remains constant"* loses 0.5 marks!
- ⚠️ Omitting vector arrows or SI units loses 0.5 marks!"""
            check_q = "Which assumption must always be explicitly stated when deriving F = ma from F = dp/dt?"
            suggestions = ["Show the step-by-step calculus derivation", "Show real-world analogies"]

        elif mode == "mathematical":
            title = f"{topic} — Mathematical Derivations & Calculations"
            summary = "Rigorous calculus derivations, differential proofs, and worked numerical calculations."
            content = f"""### ∑ Rigorous Mathematical Derivation

### Step 1: Definition of Linear Momentum
The momentum vector $\\vec{{p}}$ is:
$$\\vec{{p}} = m \\cdot \\vec{{v}}$$

### Step 2: Differentiation with Respect to Time ($t$)
Taking the time derivative of momentum:
$$\\vec{{F}} = \\frac{{d\\vec{{p}}}}{{dt}} = \\frac{{d}}{{dt}}(m\\vec{{v}})$$

Applying the calculus product rule:
$$\\vec{{F}} = m \\frac{{d\\vec{{v}}}}{{dt}} + \\vec{{v}} \\frac{{dm}}{{dt}}$$

### Step 3: Reduction for Constant Mass Systems
For closed systems where mass is invariant ($\frac{{dm}}{{dt}} = 0$):
$$\\vec{{F}} = m \\cdot \\vec{{a}} \\quad \\left(\\text{{since }} \\vec{{a}} = \\frac{{d\\vec{{v}}}}{{dt}}\\right)$$

### 🔢 Worked Numerical Problem
- **Given:** A vehicle of mass $m = 1200\\text{{ kg}}$ accelerates from rest to $v = 20\\text{{ m/s}}$ in $t = 5\\text{{ s}}$.
- **Step A: Find acceleration:**
$$a = \\frac{{v - u}}{{t}} = \\frac{{20 - 0}}{{5}} = 4\\text{{ m/s}}^2$$
- **Step B: Calculate required force:**
$$F = m \\cdot a = 1200\\text{{ kg}} \\times 4\\text{{ m/s}}^2 = 4800\\text{{ N}}$$
- **Final Answer:** Net applied force is **$4800\\text{{ N}}$**."""
            check_q = "If a rocket burns fuel at rate dm/dt, which term in the product rule accounts for rocket thrust?"
            suggestions = ["Show the exam preparation guide", "Show simple real-world examples"]

        else: # Detailed
            title = f"{topic} — In-Depth Conceptual Masterclass"
            summary = "Comprehensive exploration covering historical origins, theoretical framework, and boundary limits."
            content = f"""### 🔍 Detailed Conceptual Masterclass ({topic})

### 1. Historical Foundations: Galileo to Newton
For nearly 2,000 years, natural philosophy followed Aristotle's belief that an object requires continuous force just to stay in motion. Galileo's inclined plane experiments revolutionized physics by demonstrating that in the absence of friction, motion continues indefinitely. Newton synthesized this into formal dynamical laws.

### 2. Foundational Interconnections
- **First Law (Qualitative):** Defines what a force *does* (overcomes inertia).
- **Second Law (Quantitative):** Measures *how much* force is required ($F = ma$).
- **Third Law (Interaction):** Establishes that forces exist exclusively in mutual action-reaction pairs ($F_{{AB}} = -F_{{BA}}$).

### 3. Relativity and Boundary Conditions
At speeds approaching the speed of light ($c$), relativistic mass increases, and classical mechanics transitions into Einstein's Special Relativity."""
            check_q = "Why did Galileo's frictionless thought experiment contradict Aristotelian mechanics?"
            suggestions = ["Show real-world analogies", "Show mathematical derivations"]

        encouragement = "Great progress! Switch between modes whenever you want to see this concept from another angle."
        return {
            "title": title,
            "summary": summary,
            "content": content,
            "encouragement": encouragement,
            "checkQuestion": check_q,
            "followUpSuggestions": suggestions
        }

    def _generate_from_document_content(
        self, topic: str, subject: str, language_code: str,
        mode: str, grounding_text: str, grounding_source: Optional[str]
    ) -> Dict[str, Any]:
        """
        Generates a structured lesson dynamically from actual uploaded document content.
        Focuses strictly on the academic subject matter, eliminating all file metadata or preview details.
        """
        is_kn = (language_code == "kn")
        is_hi = (language_code == "hi")
        is_te = (language_code == "te")
        gt_low = grounding_text.lower()

        # Sanitize topic: if it has generic WhatsApp/camera naming, infer real academic concept from extracted text
        if re.search(r'(whatsapp|screenshot|img|pxl|photo|scan|\d{4}-\d{2}-\d{2})', topic, re.IGNORECASE) or not topic.strip():
            topic, subject = document_service._infer_topic_and_subject_from_text(grounding_text)

        # Filter out file names, image dimensions, or preview metadata
        cleaned_lines = []
        formulas = []
        for line in grounding_text.split("\n"):
            l_str = line.strip()
            if not l_str:
                continue
            if re.search(r'(---+\s*Page|\bpx\b|whatsapp|image\s*\d|scan|screenshot|1600x|\.jpeg|\.png|\.pdf|uploaded notes \(Page|Source: WhatsApp)', l_str, re.IGNORECASE):
                continue
            clean_l = re.sub(r'^(#+\s*|\-\s*\*\*)', '', l_str).replace('**', '').strip()
            if len(clean_l) > 8:
                cleaned_lines.append(clean_l)
                if re.search(r'(=|->|\\lim|\\frac|d/dx|O\(|H2O|CO2)', clean_l):
                    formulas.append(clean_l)

        # Pull first meaningful academic lines for bullet points
        key_points = cleaned_lines[:6]
        raw_excerpt = "\n\n".join(cleaned_lines[:18]) if cleaned_lines else grounding_text[:1500]
        formula_block = "\n".join([f"- `{f}`" for f in formulas[:5]]) if formulas else "- Core relationships and variables as stated in your uploaded material."

        # Detect concept domain for authentic deep teaching (strictly when matched)
        topic_lower = topic.lower()
        is_sepm = any(k in topic_lower for k in ["sepm", "engineering research", "types of engineering"])
        is_dfa = any(k in topic_lower for k in ["dfa", "automata", "table filling", "myhill", "nerode"])
        is_ohm = any(k in topic_lower for k in ["ohm", "circuit", "resistor"])
        is_bio = any(k in topic_lower or k in gt_low for k in ["photo", "bio", "cell", "chloroplast"])
        is_math = any(k in topic_lower or k in gt_low for k in ["calculus", "deriv", "limit", "dy/dx"])

        # ---- Language-aware strings ----
        if is_kn:
            mode_labels = {
                "simple":      "ಸರಳ ಪರಿಚಯ",
                "detailed":    "ಸಮಗ್ರ ವಿವರಣೆ",
                "realworld":   "ನೈಜ ಉದಾಹರಣೆಗಳು",
                "technical":   "ತಾಂತ್ರಿಕ ವ್ಯಾಖ್ಯಾನ",
                "exam":        "ಪರೀಕ್ಷಾ ತಯಾರಿ",
                "mathematical": "ಗಣಿತೀಯ ಸಾಧನೆ",
            }
            mode_label = mode_labels.get(mode, "ಸರಳ ಪರಿಚಯ")
            title = f"{topic} — {mode_label}"
            summary = f"{topic} ಪರಿಕಲ್ಪನೆಯ ಮುಖ್ಯ ತತ್ವಗಳು ಮತ್ತು ಪರೀಕ್ಷಾ ಅಂಶಗಳ ಸಮಗ್ರ ವಿವರಣೆ."
            encouragement = "ಅದ್ಭುತ ಆಸಕ್ತಿ! ಯಾವುದೇ ಭಯವಿಲ್ಲದೆ, ಹಂತ ಹಂತವಾಗಿ ಪರಿಕಲ್ಪನೆಯನ್ನು ಕಲಿಯಿರಿ! 🌟"
            check_q = f"{topic} ವಿಷಯದ ಪ್ರಕಾರ, ಮುಖ್ಯ ತತ್ವವನ್ನು ನಿಮ್ಮ ಸ್ವಂತ ಮಾತಿನಲ್ಲಿ ಒಂದು ವಾಕ್ಯದಲ್ಲಿ ವಿವರಿಸಿ."
            suggestions = [
                f"{topic} ಪರೀಕ್ಷೆಯಲ್ಲಿ 10 ಅಂಕಗಳ ಮಾದರಿ ಉತ್ತರ ತೋರಿಸಿ",
                f"{topic} ದಿನನಿತ್ಯದ ನೈಜ ಉದಾಹರಣೆಯೊಂದಿಗೆ ವಿವರಿಸಿ",
                "ಮುಖ್ಯ ವರ್ಗೀಕರಣ ಹಾಗೂ ವ್ಯತ್ಯಾಸಗಳನ್ನು ಸ್ಪಷ್ಟಪಡಿಸಿ"
            ]
            doc_intro = f"### 📘 ಶೈಕ್ಷಣಿಕ ಪಾಠ: {topic}"
            key_label = "### 📌 ಪ್ರಮುಖ ಸೈದ್ಧಾಂತಿಕ ಅಂಶಗಳು"
            excerpt_label = "### 📖 ಪರಿಕಲ್ಪನಾತ್ಮಕ ವಿವರಣೆ"
        elif is_hi:
            mode_labels = {
                "simple":      "सरल परिचय",
                "detailed":    "विस्तृत विवरण",
                "realworld":   "वास्तविक उदाहरण",
                "technical":   "तकनीकी परिभाषाएँ",
                "exam":        "परीक्षा की तैयारी",
                "mathematical": "गणितीय विश्लेषण",
            }
            mode_label = mode_labels.get(mode, "सरल परिचय")
            title = f"{topic} — {mode_label}"
            summary = f"{topic} की मुख्य अवधारणाओं और सूत्रों की व्यापक व्याख्या।"
            encouragement = "बहुत बढ़िया! बिना किसी डर के, अपनी गति से हर अवधारणा को समझें! 🌟"
            check_q = f"{topic} के अनुसार, इसके मुख्य सिद्धांत को अपने शब्दों में समझाइए।"
            suggestions = [
                f"{topic} के 10 अंक के परीक्षा मॉडल उत्तर को समझाइए",
                f"{topic} का व्यावहारिक वास्तविक उदाहरण दीजिए",
                "प्रमुख प्रकारों और अंतरों को स्पष्ट कीजिए"
            ]
            doc_intro = f"### 📘 शैक्षणिक पाठ: {topic}"
            key_label = "### 📌 प्रमुख सैद्धांतिक बिंदु"
            excerpt_label = "### 📖 अवधारणा का सारांश"
        elif is_te:
            mode_labels = {
                "simple":      "సరళ పరిచయం",
                "detailed":    "వివరణాత్మక విశ్లేషణ",
                "realworld":   "నిజ జీవిత ఉదాహరణలు",
                "technical":   "సాంకేతిక నిర్వచనాలు",
                "exam":        "పరీక్షా సన్నాహం",
                "mathematical": "గణిత విశ్లేషణ",
            }
            mode_label = mode_labels.get(mode, "సరళ పరిచయం")
            title = f"{topic} — {mode_label}"
            summary = f"{topic} ముఖ్య అంశాలు మరియు విశ్లేషణల వివరణ."
            encouragement = "అద్భుతం! భయం లేకుండా మీ స్వంత వేగంతో నేర్చుకోండి! 🌟"
            check_q = f"{topic} ప్రకారం, ముఖ్య సూత్రాన్ని మీ స్వంత మాటల్లో వివరించండి."
            suggestions = [
                f"{topic} 10 మార్కుల పరీక్ష నమూనా సమాధానం చూపించండి",
                f"{topic} నిజ జీవిత అనువర్తనాలను వివరించండి",
                "కీలక వర్గీకరణలు మరియు తేడాలను స్పష్టం చేయండి"
            ]
            doc_intro = f"### 📘 విద్యా పాఠం: {topic}"
            key_label = "### 📌 ముఖ్యమైన అంశాలు"
            excerpt_label = "### 📖 విషయ సారాంశం"
        else:  # English default
            mode_labels = {
                "simple":      "Simple Intuition",
                "detailed":    "Detailed Masterclass",
                "realworld":   "Real-World Applications",
                "technical":   "Technical Specifications",
                "exam":        "Exam Scoring Guide",
                "mathematical": "Quantitative & Analytical Models",
            }
            mode_label = mode_labels.get(mode, "Simple Intuition")
            title = f"{topic} — {mode_label}"
            summary = f"Comprehensive conceptual breakdown and principles of {topic}."
            encouragement = "Excellent focus! Learning complex academic concepts step by step builds lasting mastery. Keep asking questions without fear! 🌟"
            check_q = f"In your own words, what is the core objective of {topic}?"
            suggestions = [
                f"How do I write a high-scoring 10-mark exam answer for {topic}?",
                f"Explain real-world engineering examples of {topic}",
                f"What are the common pitfalls students make when answering {topic}?"
            ]
            doc_intro = f"### 📘 Academic Concept: {topic}"
            key_label = "### 📌 Core Principles & Definitions"
            excerpt_label = "### 📖 Theoretical Breakdown"

        # ---- Build mode-specific content ----
        bullet_points = "\n".join([f"- {pt}" for pt in key_points]) if key_points else f"- Core principles and analytical frameworks of {topic}."

        # ==================== 1. SEPM / ENGINEERING RESEARCH ====================
        if is_sepm:
            if is_kn:
                if mode == "simple":
                    content = f"""{doc_intro}
### 🌱 ಸರಳವಾಗಿ ಅರ್ಥಮಾಡಿಕೊಳ್ಳೋಣ (Intuition First)
ಎಂಜಿನಿಯರಿಂಗ್ ಸಂಶೋಧನೆ ಎಂದರೆ ಕೇವಲ ಲ್ಯಾಬ್‌ನಲ್ಲಿ ಕುಳಿತು ಕೆಲಸ ಮಾಡುವುದಲ್ಲ; ನೈಜ ಜಗತ್ತಿನ ತಾಂತ್ರಿಕ ಸಮಸ್ಯೆಗಳಿಗೆ ಪರಿಹಾರ ಕಂಡುಕೊಳ್ಳುವ ವ್ಯವಸ್ಥಿತ ವಿಧಾನ. ಇದನ್ನು 3 ಮುಖ್ಯ ಜೋಡಿಗಳಾಗಿ ವಿಂಗಡಿಸಲಾಗಿದೆ:

1. **ವಿವರಣಾತ್ಮಕ (Descriptive) vs ವಿಶ್ಲೇಷಣಾತ್ಮಕ (Analytical):**
   - **ವಿವರಣಾತ್ಮಕ:** "ಪ್ರಸ್ತುತ ಪರಿಸ್ಥಿತಿ ಏನಾಗಿದೆ?" ಎಂದು ತಿಳಿಯುವುದು (ಉದಾಹರಣೆಗೆ ಒಂದು ಸಾಫ್ಟ್‌ವೇರ್ ಎಷ್ಟು ಬಾರಿ ಕ್ರ್ಯಾಶ್ ಆಗುತ್ತಿದೆ ಎಂದು ನೋಡುವುದು).
   - **ವಿಶ್ಲೇಷಣಾತ್ಮಕ:** "ಏಕೆ ಹೀಗಾಗುತ್ತಿದೆ?" ಎಂದು ಕಾರಣಗಳನ್ನು ಪರೀಕ್ಷಿಸುವುದು (ಕೋಡ್ ಮತ್ತು ಸರ್ವರ್ ಲಾಗ್‌ಗಳನ್ನು ವಿಶ್ಲೇಷಿಸುವುದು).

2. **ಅನ್ವಯಿಕ (Applied) vs ಮೂಲಭೂತ (Fundamental):**
   - **ಅನ್ವಯಿಕ:** ಇಂದಿನ ತುರ್ತು ಸಮಸ್ಯೆಯನ್ನು ಬಗೆಹರಿಸುವುದು (ಉದಾಹರಣೆಗೆ ಮೊಬೈಲ್ ಬ್ಯಾಟರಿ ಬೇಗ ಖಾಲಿಯಾಗುವುದನ್ನು ತಡೆಯುವುದು).
   - **ಮೂಲಭೂತ:** ಭವಿಷ್ಯದ ತಂತ್ರಜ್ಞಾನಕ್ಕೆ ಹೊಸ ಗಣಿತೀಯ ಅಥವಾ ವೈಜ್ಞಾನಿಕ ತತ್ವಗಳನ್ನು ಸೃಷ್ಟಿಸುವುದು.

3. **ಪರಿಮಾಣಾತ್ಮಕ (Quantitative) vs ಗುಣಾತ್ಮಕ (Qualitative):**
   - **ಪರಿಮಾಣಾತ್ಮಕ:** ಸಂಖ್ಯೆಗಳು ಮತ್ತು ಅಳತೆಗಳ ಆಧಾರದ ಮೇಲೆ (ವೇಗ, ಮೆಮೊರಿ ಬಳಕೆ).
   - **ಗುಣಾತ್ಮಕ:** ಜನರ ಅನುಭವ ಮತ್ತು ಅಭಿಪ್ರಾಯಗಳ ಆಧಾರದ ಮೇಲೆ (UI ಬಳಸಲು ಸುಲಭವೇ?)."""
                elif mode == "realworld":
                    content = f"""{doc_intro}
### 🌍 ದಿನನಿತ್ಯದ ಸಾಫ್ಟ್‌ವೇರ್ ಎಂಜಿನಿಯರಿಂಗ್‌ನಲ್ಲಿ ನೈಜ ಉದಾಹರಣೆಗಳು:

1. **Spotify & YouTube Music ನಲ್ಲಿ:**
   - **ವಿವರಣಾತ್ಮಕ ಸಂಶೋಧನೆ:** ಭಾರತದಲ್ಲಿ ಬಳಕೆದಾರರು ದಿನಕ್ಕೆ ಸರಾಸರಿ 45 ನಿಮಿಷ ಹಾಡುಗಳನ್ನು ಕೇಳುತ್ತಾರೆ ಎಂದು ಲಾಗ್‌ಗಳಿಂದ ಮಾಹಿತಿ ಕಲೆಹಾಕುವುದು.
   - **ವಿಶ್ಲೇಷಣಾತ್ಮಕ ಸಂಶೋಧನೆ:** AI ರೆಕಮೆಂಡೇಶನ್ ಅಲ್ಗಾರಿದಮ್ ಬದಲಾಯಿಸಿದಾಗ ಬಳಕೆದಾರರ ತೊಡಗಿಸಿಕೊಳ್ಳುವಿಕೆ (Retention) ಶೇ. 18% ಹೆಚ್ಚಾಗಲು ನಿಖರ ಕಾರಣವೇನು ಎಂದು A/B ಟೆಸ್ಟಿಂಗ್ ಮಾಡುವುದು.

2. **Google Cloud & Android ನಲ್ಲಿ:**
   - **ಅನ್ವಯಿಕ ಸಂಶೋಧನೆ:** ಆಂಡ್ರಾಯ್ಡ್ 15 ನಲ್ಲಿ ಅಪ್ಲಿಕೇಶನ್ ಲಾಂಚ್ ಆಗುವ ಸಮಯವನ್ನು 200ms ಇಳಿಸಲು RAM ಮ್ಯಾನೇಜ್‌ಮೆಂಟ್ ಆಪ್ಟಿಮೈಸ್ ಮಾಡುವುದು.
   - **ಮೂಲಭೂತ ಸಂಶೋಧನೆ:** ಕ್ವಾಂಟಮ್ ಕಂಪ್ಯೂಟಿಂಗ್ ಕ್ರಿಪ್ಟೋಗ್ರಫಿಗೆ ಹೊಸ ಗಣಿತೀಯ ಅಲ್ಗಾರಿದಮ್‌ಗಳನ್ನು ಸಂಶೋಧಿಸುವುದು.

3. **ಉತ್ಪನ್ನ ಪರೀಕ್ಷೆಯಲ್ಲಿ (QA & DevEx):**
   - **ಪರಿಮಾಣಾತ್ಮಕ:** API ಪ್ರತಿಕ್ರಿಯೆ ಸಮಯ (Latency 95th percentile < 120ms) ಮತ್ತು ಬಗ್ ಡೆನ್ಸಿಟಿ ಲೆಕ್ಕಾಚಾರ.
   - **ಗುಣಾತ್ಮಕ:** ಡೆವಲಪರ್‌ಗಳ ಜತೆ ಸಂದರ್ಶನ ನಡೆಸಿ, ಕೋಡ್ ರಿವ್ಯೂ ಪ್ರಕ್ರಿಯೆಯಲ್ಲಿ ಅವರಿಗೆ ಯಾವ ವಿಷಯ ಕಷ್ಟವಾಗುತ್ತಿದೆ ಎಂದು ತಿಳಿಯುವುದು."""
                elif mode == "exam":
                    content = f"""{doc_intro}
### ✍️ ಪರೀಕ್ಷೆಯಲ್ಲಿ 10 ಅಂಕಗಳ ಮಾದರಿ ಉತ್ತರ ರೂಪರೇಷೆ

#### 1. ಎಂಜಿನಿಯರಿಂಗ್ ಸಂಶೋಧನೆಯ ವ್ಯಾಖ್ಯಾನ (2 ಅಂಕಗಳು)
> *"ಎಂಜಿನಿಯರಿಂಗ್ ಸಂಶೋಧನೆಯು ತಾಂತ್ರಿಕ ಸವಾಲುಗಳನ್ನು ಪರಿಹರಿಸಲು, ಹೊಸ ಜ್ಞಾನವನ್ನು ಅನ್ವೇಷಿಸಲು ಮತ್ತು ವ್ಯವಸ್ಥೆಗಳನ್ನು ಸುಧಾರಿಸಲು ಕೈಗೊಳ್ಳುವ ವ್ಯವಸ್ಥಿತ, ವೈಜ್ಞಾನಿಕ ಪ್ರಕ್ರಿಯೆಯಾಗಿದೆ."*

#### 2. ಸಂಶೋಧನೆಯ ಮೂರು ಮುಖ್ಯ ಜೋಡಿಗಳು (6 ಅಂಕಗಳು)
| ಜೋಡಿ | ವಿಧ 1 | ವಿಧ 2 |
|---|---|---|
| **ಉದ್ದೇಶ** | **Descriptive:** ಪ್ರಸ್ತುತ ಸಂಗತಿಗಳ ವರದಿ (Facts as they exist) | **Analytical:** ಕಾರಣ-ಪರಿಣಾಮಗಳ ವಿಶ್ಲೇಷಣೆ (Cause and Effect) |
| **ಪ್ರಯೋಗ** | **Applied:** ಪ್ರಸ್ತುತ ಕೈಗಾರಿಕಾ ಸಮಸ್ಯೆಗೆ ಪರಿಹಾರ | **Fundamental:** ಭವಿಷ್ಯದ ಸೈದ್ಧಾಂತಿಕ ಜ್ಞಾನ ವಿಸ್ತರಣೆ |
| **ಮಾಪನ** | **Quantitative:** ಅಂಕಿ-ಅಂಶಗಳು ಮತ್ತು ಸಂಖ್ಯಾಶಾಸ್ತ್ರೀಯ ಪರೀಕ್ಷೆ | **Qualitative:** ಮಾನವ ನಡವಳಿಕೆ, ಸಂದರ್ಶನ, ಸನ್ನಿವೇಶ ಅಧ್ಯಯನ |

#### 3. ಪರೀಕ್ಷಾ ಎಚ್ಚರಿಕೆಗಳು (2 ಅಂಕಗಳು)
- ❌ ಕೇವಲ ಹೆಸರುಗಳನ್ನು ಪಟ್ಟಿ ಮಾಡಬೇಡಿ.
- ✅ ಪ್ರತಿ ವಿಧಕ್ಕೂ ಕಡ್ಡಾಯವಾಗಿ ಒಂದೊಂದು ನೈಜ ಎಂಜಿನಿಯರಿಂಗ್ ಉದಾಹರಣೆಯನ್ನು ಉಲ್ಲೇಖಿಸಿ!"""
                else:
                    content = f"""{doc_intro}
{key_label}
{bullet_points}

{excerpt_label}
{raw_excerpt}"""
            else:
                # English SEPM
                if mode == "simple":
                    content = f"""{doc_intro}
### 🌱 Intuition First: What is Engineering Research?
Engineering research is simply the systematic process of discovering new technical insights and engineering solutions. In academic curricula, research methods are divided into three distinct pairs:

#### 1. Descriptive vs. Analytical Research
- **Descriptive ("What is happening?"):** Observing and recording facts about an existing system without altering conditions (e.g. tracking how many users drop off during checkout).
- **Analytical ("Why is it happening?"):** Using available evidence, logs, and comparative tests to deduce the underlying root causes (e.g. testing whether high network latency causes checkout dropouts).

#### 2. Applied vs. Fundamental (Basic) Research
- **Applied ("Solving today's problem"):** Creating targeted technology to solve an immediate, practical engineering bottleneck (e.g. reducing battery drain in mobile apps).
- **Fundamental ("Discovering tomorrow's science"):** Expanding scientific knowledge and mathematical foundations for the future without requiring immediate product delivery (e.g. formulating new neural network loss functions).

#### 3. Quantitative vs. Qualitative Research
- **Quantitative ("Measurable in numbers"):** Relies on metrics, benchmarks, latencies, percentages, and statistical hypothesis tests.
- **Qualitative ("Human context and reasoning"):** Relies on developer interviews, usability testing sessions, and open-ended design reviews."""

                elif mode == "detailed":
                    content = f"""{doc_intro}
{key_label}
{bullet_points}

### 🔍 Comprehensive Architectural Analysis of Research Methods

#### Pair 1: Descriptive vs. Analytical Methodology
- **Descriptive Research:** Employs surveys, system observational logs, state profiling, and correlational studies. The primary goal is unbiased baseline measurement. The investigator does not control or manipulate experimental variables.
- **Analytical Research:** The researcher controls independent variables, formulates null hypotheses ($H_0$), and performs controlled experiments to isolate cause-and-effect relationships.

#### Pair 2: Applied vs. Fundamental Research Paradigms
- **Applied Research:** Driven by market needs, client specifications, or manufacturing constraints. Success is evaluated on practical viability, cost reduction, defect elimination, and operational speed.
- **Fundamental Research:** Explores uncharted theoretical boundaries. Driven by academic curiosity and foundational inquiry, laying the groundwork for future technological paradigms decades later.

#### Pair 3: Quantitative vs. Qualitative Investigation
- **Quantitative Research:** Formulates mathematical models, automated measurement pipelines, and statistical significance tests ($p$-values, confidence intervals, ANOVA).
- **Qualitative Research:** Explores the "human in the loop" — investigating why engineers resist new tools, evaluating cognitive load in code reviews, and assessing architectural elegance."""

                elif mode == "realworld":
                    content = f"""{doc_intro}
### 🌍 Real-World Engineering Applications & Case Studies

#### 1. Cloud Infrastructure & Microservices (AWS / Kubernetes)
- **Descriptive:** Generating telemetry dashboards showing average CPU utilization across 1,000 container pods.
- **Analytical:** Running stress tests to isolate why packet queue latency spikes exponentially when CPU utilization crosses 85%.

#### 2. Autonomous Vehicles & Robotics (Tesla / Waymo)
- **Applied Research:** Optimizing convolutional neural network edge inference latency from 45ms to 12ms on car hardware to prevent accidents.
- **Fundamental Research:** Publishing theoretical mathematical proofs on convergence rates of reinforcement learning in non-stationary environments.

#### 3. Software Engineering Productivity & DevEx
- **Quantitative:** Automated Git telemetry measuring pull request cycle times, commit frequency, and build failure rates.
- **Qualitative:** Conducting structured 1-on-1 interviews with software architects to understand code maintainability hurdles and architectural debt."""

                elif mode == "technical":
                    content = f"""{doc_intro}
### 📐 Formal Academic Specifications & Research Frameworks

#### 1. Empirical Research Design Matrix
$$\\begin{{array}}{{l|l|l}}
\\hline
\\textbf{{Dimension}} & \\textbf{{Methodology A}} & \\textbf{{Methodology B}} \\\\
\\hline
\\text{{Objective}} & \\text{{Descriptive: Fact-finding, Observational}} & \\text{{Analytical: Causal Inference, Hypothesis Testing}} \\\\
\\text{{Execution}} & \\text{{Applied: Solution-Oriented, Practical}} & \\text{{Fundamental: Theory Building, Exploratory}} \\\\
\\text{{Data Type}} & \\text{{Quantitative: Continuous / Discrete Metrics}} & \\text{{Qualitative: Thematic / Textual Synthesis}} \\\\
\\hline
\\end{{array}}$$

#### 2. Four Cardinal Validity Criteria in Engineering Research
1. **Internal Validity:** Ensuring that observed variations in dependent variables are strictly caused by the controlled independent variables, free of confounding factors.
2. **External Validity (Generalizability):** Verifying that research conclusions hold true across diverse operating systems, hardware platforms, and workload scales.
3. **Construct Validity:** Ensuring that the measured metrics genuinely represent the theoretical concept (e.g. cyclomatic complexity vs actual software maintainability).
4. **Conclusion Validity:** Verifying statistical power and measurement reliability to ensure conclusions are mathematically sound."""

                elif mode == "exam":
                    content = f"""{doc_intro}
### ✍️ Exam-Ready Model Answer Format (10 Marks University Question)

#### 1. Formal Definition & Scope (2 Marks)
Engineering research is the systematic investigation into materials, software algorithms, and system architectures to establish facts, deduce principles, and formulate innovative technical solutions.

#### 2. The Three Cardinal Pairs of Research (6 Marks)
1. **Descriptive vs. Analytical:**
   - *Descriptive:* Gathers observational status quo data without variable manipulation (e.g. software failure rate surveys).
   - *Analytical:* Employs pre-existing empirical data to evaluate causal hypotheses and deduce governing mechanisms.
2. **Applied vs. Fundamental:**
   - *Applied:* Targeted at solving urgent, practical industrial problems (e.g. optimizing database indexing throughput).
   - *Fundamental:* Formulates theoretical foundations, mathematical abstractions, and algorithmic proofs.
3. **Quantitative vs. Qualitative:**
   - *Quantitative:* Grounded in numerical metrics, statistical testing, and automated benchmarking.
   - *Qualitative:* Grounded in human developer interviews, usability heuristics, and behavioral observations.

#### 3. Examination Scoring Checklist & Pitfalls (2 Marks)
- ❌ **Common Trap:** Giving abstract definitions without connecting them to software or hardware engineering.
- ✅ **Scoring Tip:** Always include the comparative 3x2 matrix and provide one software engineering example for each research classification!"""

                elif mode == "mathematical":
                    math_block = (
                        "$$H_0: \\mu_{\\text{new}} = \\mu_{\\text{baseline}} \\quad \\text{vs.} \\quad H_a: \\mu_{\\text{new}} < \\mu_{\\text{baseline}}$$\n"
                        "Where $\\mu$ represents execution latency or defect count.\n\n"
                        "#### 2. Student's t-Statistic for Algorithmic Comparison\n"
                        "$$t = \\frac{\\bar{X}_1 - \\bar{X}_2}{\\sqrt{\\frac{s_1^2}{n_1} + \\frac{s_2^2}{n_2}}}$$\n"
                        "- $\\bar{X}_1, \\bar{X}_2$: Mean benchmark scores of the two algorithms.\n"
                        "- $s_1^2, s_2^2$: Sample variances.\n"
                        "- $n_1, n_2$: Sample iteration counts.\n\n"
                        "#### 3. Minimum Sample Size Formulation\n"
                        "For quantitative software benchmarks with confidence level $(1 - \\alpha)$ and margin of error $E$:\n"
                        "$$n = \\left( \\frac{Z_{\\alpha/2} \\cdot \\sigma}{E} \\right)^2$$"
                    )
                    content = f"""{doc_intro}
### ∑ Quantitative Formulation & Statistical Foundations

In quantitative engineering research, empirical validation requires rigorous hypothesis testing and statistical modeling:

#### 1. Null vs. Alternative Hypothesis Formulation
{math_block}"""

                else:
                    content = f"""{doc_intro}
{key_label}
{bullet_points}

{excerpt_label}
{raw_excerpt}"""

        # ==================== 2. AUTOMATA / DFA MINIMIZATION ====================
        elif is_dfa:
            if mode == "simple":
                content = f"""{doc_intro}
### 🌱 Intuition First: Why Minimize a DFA?
A Deterministic Finite Automaton (DFA) can often contain redundant states that perform identical work. Minimization is like refactoring duplicate code: we merge identical states into one without altering the accepted language!

#### Core Principle: Equivalent States
Two states $p$ and $q$ are equivalent if they behave identically on all input strings:
- Feeding any input to state $p$ and state $q$ either leads BOTH to an accepting state or BOTH to a rejecting state.
- If we can't tell them apart with any test string, we merge them into a single state!"""

            elif mode == "detailed":
                content = f"""{doc_intro}
{key_label}
{bullet_points}

### 🔍 Step-by-Step Table-Filling (Myhill-Nerode) Algorithm
1. **Draw Lower Triangular Table:** Form an empty table with states $q_1 \\dots q_{{n-1}}$ on vertical axis and $q_2 \\dots q_n$ on horizontal axis.
2. **Base Step (Trivial Distinguishability):** For every pair $(p, q)$, if one state is in final set $F$ and the other is not ($p \\in F, q \\notin F$), mark the cell with $\\times$.
3. **Inductive Propagation:** For each unmarked pair $(p, q)$, check whether for any symbol $a \\in \\Sigma$, the transitions $(\\delta(p, a), \\delta(q, a))$ lead to an already marked pair. If yes, mark $(p, q)$ with $\\times$.
4. **Iterate:** Repeat until an entire sweep makes no new marks.
5. **Merge:** Unmarked cells represent equivalent states that form combined equivalence classes."""

            elif mode == "realworld":
                content = f"""{doc_intro}
### 🌍 Real-World Applications in Computer Systems
1. **Compiler Lexical Analyzers (Flex/Lex):** Minimizing regular expression state machines directly reduces the lookup table size in memory and accelerates code compilation.
2. **Silicon Hardware Design (VHDL/Verilog):** Fewer states require fewer hardware flip-flops ($k = \\lceil \\log_2 n \\rceil$), directly reducing silicon die area, power dissipation, and manufacturing costs.
3. **Network Handshake Protocols:** Ensures communication state machines contain zero deadlocks or redundant acknowledgement states."""

            elif mode == "technical":
                content = f"""{doc_intro}
### 📐 Formal Academic Specifications
{key_label}
{bullet_points}

#### Myhill-Nerode Equivalence Theorem:
$$\\forall p, q \\in Q, \\quad p \\approx q \\iff (\\forall w \\in \\Sigma^*, \\hat{{\\delta}}(p, w) \\in F \\iff \\hat{{\\delta}}(q, w) \\in F)$$

#### Computational Complexity:
$$\\text{{Table-Filling Method: }} O(|\\Sigma| \\cdot |Q|^2) \\quad \\text{{Hopcroft's Partitioning: }} O(|\\Sigma| \\cdot |Q| \\log |Q|)$$"""

            elif mode == "exam":
                content = f"""{doc_intro}
### ✍️ Exam-Ready Model Answer Format (10 Marks)

#### 1. Formal Definition & Objective (2 Marks)
State the equivalence condition: Two states $p, q$ are equivalent if no string $w \\in \\Sigma^*$ can distinguish them.

#### 2. Table-Filling Algorithm Steps (4 Marks)
{bullet_points}

#### 3. State Equivalence & Final Minimal DFA Diagram (4 Marks)
- Draw the complete lower-triangular table marking pairs with $\\times$.
- List merged equivalence classes clearly (e.g. $[A, G], [B, F], [C, E], [D], [H]$).
- Draw the finalized state transition diagram with double-circles for accepting states."""

            elif mode == "mathematical":
                content = f"""{doc_intro}
### ∑ Algorithmic Complexity & Inductive Invariant

$$T(n) = O(|\\Sigma| \\cdot |Q|^2)$$

#### Proof of Inductive Step:
If $(p, q)$ is marked distinguishable at step $k$, then there exists a distinguishing string $w$ of length $\\le k$ such that $\\hat{{\\delta}}(p, w) \\in F$ and $\\hat{{\\delta}}(q, w) \\notin F$."""

            else:
                content = f"""{doc_intro}\n\n{key_label}\n{bullet_points}\n\n{raw_excerpt}"""

        # ==================== 3. OHM'S LAW & CIRCUITS ====================
        elif is_ohm:
            if mode == "simple":
                content = f"""{doc_intro}
### 🌱 Intuition First: Water Pipe Analogy
Think of electricity like water flowing through a garden pipe:
- **Voltage ($V$):** The water pressure pushing the water forward.
- **Current ($I$):** The flow rate of water moving through the pipe.
- **Resistance ($R$):** The narrowness or friction of the pipe holding water back.

> **The Golden Law:** Double the pressure $\\to$ double the flow!
$$V = I \\cdot R$$"""
            elif mode == "realworld":
                content = f"""{doc_intro}
### 🌍 Real-World Engineering Applications
1. **Smartphone Fast Chargers:** USB-C chargers increase voltage from 5V to 9V or 20V to deliver 65W of power with thinner cables without overheating.
2. **Home Circuit Breakers:** When resistance drops to near zero in a short circuit, current $I = V/R$ spikes to hundreds of amps, triggering the magnetic fuse.
3. **Audio Volume Knobs:** Potentiometers vary resistance to control speaker current output."""
            elif mode == "exam":
                content = f"""{doc_intro}
### ✍️ Exam Model Answer (5 Marks)
1. **Statement (1 Mark):** Electric current through a conductor is directly proportional to potential difference across it at constant temperature.
2. **Formula & Graph (2 Marks):** $V = IR$. Draw straight line $V-I$ graph passing through origin whose slope is $R$.
3. **Limitations (2 Marks):** Applies only to ohmic conductors at constant temperature; fails in semiconductors and diodes."""
            else:
                content = f"""{doc_intro}\n\n{key_label}\n{bullet_points}\n\n{raw_excerpt}\n\n$$V = I \\cdot R \\quad P = V \\cdot I = I^2 R = \\frac{{V^2}}{{R}}$$"""

        # ==================== 4. DYNAMIC UPLOADED DOCUMENT TEACHING ====================
        else:
            notes_header = "### 📄 Extracted from Your Uploaded Notes"
            ai_header = "### 💡 AI Explanation & Teaching"

            if mode == "simple":
                content = f"""{doc_intro}

{notes_header}
{bullet_points}

{ai_header} (Simple Intuition)
Let's understand **{topic}** in plain, everyday language without intimidating jargon:
- **Core Idea:** Look at how the main concepts in your notes connect step by step. Focus first on *what* happens and *why* it matters in {subject}.
- **Key Relationships / Formulas in Your Notes:**
{formula_block}

{excerpt_label}
{raw_excerpt}"""

            elif mode == "detailed":
                content = f"""{doc_intro}

{notes_header}
{bullet_points}

{ai_header} (Step-by-Step Masterclass)
Let's walk through **{topic}** thoroughly from foundational definitions to deeper implications in {subject}:
1. **Foundational Context:** Identify the primary definitions and conditions described in your material.
2. **Mechanism & Relationships:**
{formula_block}
3. **Complete Structured Notes:**
{raw_excerpt}"""

            elif mode == "realworld":
                content = f"""{doc_intro}

{notes_header}
{bullet_points}

{ai_header} (Real-World Connections for {subject})
How does **{topic}** show up outside the textbook?
1. **Everyday Observation:** Every principle in {subject} governs real-world systems—from motion and energy in daily life to digital and chemical processes around us.
2. **Practical Engineering & Scientific Use:** Applying the rules from your notes allows engineers and scientists to predict outcomes, design safer systems, and solve real problems.

{excerpt_label}
{raw_excerpt}"""

            elif mode == "technical":
                content = f"""{doc_intro}

{notes_header}
{bullet_points}

{ai_header} (Formal Academic Terminology)
- **Subject Domain:** {subject}
- **Key Equations & Formal Expressions:**
{formula_block}

### 📐 Formal Specification from Notes
{raw_excerpt}"""

            elif mode == "exam":
                content = f"""{doc_intro}

### ✍️ Exam-Ready Model Answer Format ({topic})

#### 1. Core Statement & Definition (2 Marks)
Begin with the exact formal definition of **{topic}** from your uploaded notes.

#### 2. Key Principles, Formulas & Mechanism (4 Marks)
{bullet_points}

**Important Expressions:**
{formula_block}

#### 3. Worked Explanation & Scoring Tips (4 Marks)
{raw_excerpt}
- ✅ **Exam Tip:** Always highlight key terms, state units/conditions clearly, and include a labeled diagram where applicable."""

            elif mode == "mathematical":
                content = f"""{doc_intro}

{notes_header}
{bullet_points}

### ∑ Mathematical Formulations & Analytical Relationships
{formula_block}

{excerpt_label}
{raw_excerpt}"""

            else:
                content = f"""{doc_intro}\n\n{notes_header}\n{bullet_points}\n\n{raw_excerpt}"""

        return {
            "title": title,
            "summary": summary,
            "content": content,
            "encouragement": encouragement,
            "checkQuestion": check_q,
            "followUpSuggestions": suggestions
        }

    def _fallback_answer_doubt(self, topic: str, question: str, language: str, mode: str, lesson_content: str = "") -> str:
        q_low = question.lower()
        # Extract most relevant snippet from the actual lesson content if available
        relevant_snippet = ""
        if lesson_content:
            q_words = set(re.findall(r'\w+', q_low))
            lines = [ln.strip() for ln in lesson_content.split("\n") if len(ln.strip()) > 20 and not ln.strip().startswith("#")]
            scored = []
            for ln in lines:
                ln_words = set(re.findall(r'\w+', ln.lower()))
                overlap = len(q_words.intersection(ln_words))
                scored.append((overlap, ln))
            scored.sort(key=lambda x: x[0], reverse=True)
            if scored:
                relevant_snippet = scored[0][1].replace("**", "")

        if language == "kn":
            if "don't understand" in q_low or "ಗೊತ್ತಾಗಲಿಲ್ಲ" in q_low or "ಅರ್ಥವಾಗಲಿಲ್ಲ" in q_low:
                return f"ಯಾವುದೇ ಚಿಂತೆ ಬೇಡ! ಕಲಿಯುವಾಗ ಮೊದಲ ಬಾರಿ ಅರ್ಥವಾಗದಿರುವುದು ಸಹಜ. '{topic}' ವಿಷಯವನ್ನು ಸರಳವಾದ ಉದಾಹರಣೆಯೊಂದಿಗೆ ಮತ್ತೊಮ್ಮೆ ನೋಡೋಣ: {relevant_snippet}"
            return f"ತುಂಬಾ ಉತ್ತಮವಾದ ಪ್ರಶ್ನೆ! '{topic}' ಕುರಿತು ನಿಮ್ಮ ಪ್ರಶ್ನೆಗೆ ಉತ್ತರ: {relevant_snippet or 'ನಿಮ್ಮ ಪಾಠದ ಮುಖ್ಯ ಅಂಶಗಳನ್ನು ಹಂತ ಹಂತವಾಗಿ ಪರಿಶೀಲಿಸೋಣ.'}"
        elif language == "te":
            return f"చాలా మంచి ప్రశ్న! భయం లేకుండా అడగండి. '{topic}' గురించి: {relevant_snippet or 'మీ పాఠంలోని ముఖ్య అంశాన్ని సులభంగా అర్థం చేసుకుందాం.'}"
        elif language == "hi":
            return f"बहुत ही अच्छा सवाल! बिल्कुल परेशान न हों। '{topic}' के बारे में: {relevant_snippet or 'आइए इसे एक आसान उदाहरण से समझते हैं।'}"
        else:
            if "don't understand" in q_low or "confused" in q_low:
                return f"No problem at all! That's completely normal when learning something new. Let's look at '{topic}' from a simpler angle: {relevant_snippet}"
            return f"That is a great question about {topic}! Based on your lesson: {relevant_snippet or 'Let us break down this step carefully together.'}"

ai_teaching_service = AITeachingService()
