import json
import re
import uuid
import httpx
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from backend.config import GEMINI_API_KEY, GEMINI_MODEL, SUPPORTED_LANGUAGES
from backend.database import get_connection
from backend.services.document_service import document_service
from backend.services.translation_service import translation_service
from backend.services.rag_service import rag_service


class AssessmentService:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.model = GEMINI_MODEL

    def _resolve_source_with_citations(self, topic: str, user_id: str, document_id: Optional[str], language: str = "en"):
        """Fetches top RAG chunks for the active student's uploaded document or recent lesson."""
        if document_id:
            rag_res = rag_service.retrieve(
                query=topic,
                user_id=user_id,
                document_id=document_id,
                language=language,
                top_k=5,
                include_system=True
            )
            if rag_res.get("contextText"):
                return rag_res["contextText"][:6000], rag_res.get("citations", [])
            doc = document_service.get_document(document_id, user_id=user_id)
            if doc and doc.get("extractedText"):
                return doc["extractedText"][:6000], []

        # Check active student's recent lesson for this topic
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT document_id, content FROM lessons WHERE user_id = ? AND topic = ? ORDER BY created_at DESC LIMIT 1",
            (user_id, topic)
        )
        row = cursor.fetchone()
        conn.close()

        if row:
            if row["document_id"]:
                rag_res = rag_service.retrieve(
                    query=topic,
                    user_id=user_id,
                    document_id=row["document_id"],
                    language=language,
                    top_k=5,
                    include_system=True
                )
                if rag_res.get("contextText"):
                    return rag_res["contextText"][:6000], rag_res.get("citations", [])
                doc = document_service.get_document(row["document_id"], user_id=user_id)
                if doc and doc.get("extractedText"):
                    return doc["extractedText"][:6000], []
            if row["content"]:
                return row["content"][:6000], []

        # Try searching across this user's own uploaded documents
        rag_res = rag_service.retrieve(query=topic, user_id=user_id, language=language, top_k=4, include_system=False)
        if rag_res.get("hasRelevantContent"):
            return rag_res["contextText"][:6000], rag_res.get("citations", [])

        return "", []

    def generate_quiz(
        self,
        topic: str,
        subject: str,
        language: str = "en",
        document_id: Optional[str] = None,
        user_id: str = "guest"
    ) -> Dict[str, Any]:
        """Generates conceptual, multi-choice, and application-based questions grounded in active material."""
        source_text, citations = self._resolve_source_with_citations(topic, user_id, document_id, language)

        if not source_text and (not topic or not topic.strip() or topic == "No Topic Selected"):
            return {
                "quizId": str(uuid.uuid4()),
                "topic": topic,
                "subject": subject,
                "language": language,
                "totalQuestions": 0,
                "requiresMaterial": True,
                "message": "Please upload study notes or select a lesson first to generate source-grounded questions.",
                "questions": [],
                "sources": []
            }

        if self.api_key and len(self.api_key.strip()) > 5:
            try:
                res = self._generate_with_gemini(topic, subject, language, source_text)
            except Exception:
                res = self._generate_source_grounded_quiz(topic, subject, language, source_text)
        else:
            res = self._generate_source_grounded_quiz(topic, subject, language, source_text)

        res["sources"] = citations
        return res

    def _generate_with_gemini(self, topic: str, subject: str, language: str, source_text: str) -> Dict[str, Any]:
        lang_name = SUPPORTED_LANGUAGES.get(language, SUPPORTED_LANGUAGES["en"])["name"]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        prompt = f"""Generate a 3-question adaptive conceptual quiz strictly grounded in the student's uploaded material.
Topic: {topic}
Subject: {subject}
Language: {lang_name} ({language})

Source Material:
{source_text[:4000]}

CRITICAL: All questions, options, explanations, and common misconceptions MUST BE IN {lang_name} ({language}) and strictly test concepts from the Source Material!
Return JSON:
{{
  "quizId": "{str(uuid.uuid4())}",
  "topic": "{topic}",
  "subject": "{subject}",
  "language": "{language}",
  "totalQuestions": 3,
  "questions": [
    {{
      "id": "q1",
      "type": "conceptual",
      "difficulty": "medium",
      "question": "Question in {lang_name}",
      "options": ["Option A in {lang_name}", "Option B", "Option C", "Option D"],
      "correctAnswerIndex": 0,
      "explanation": "Detailed explanation in {lang_name} why option A is correct",
      "commonMisconception": "Common student misunderstanding in {lang_name}"
    }}
  ]
}}"""
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.3, "responseMimeType": "application/json"}
        }
        with httpx.Client(timeout=25.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            raw = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(raw)

    def _generate_source_grounded_quiz(self, topic: str, subject: str, language: str, source_text: str) -> Dict[str, Any]:
        """Builds source-grounded questions dynamically from extracted concepts, then translates fully if language != 'en'."""
        lines = [ln.strip() for ln in source_text.split("\n") if len(ln.strip()) > 15 and not ln.strip().startswith("#")]
        clean_sents: List[str] = []
        for ln in lines:
            cl = re.sub(r'^(#+\s*|\-\s*|\*\s*|\d+[\.\)]\s*)', '', ln).replace("**", "").strip()
            if len(cl) > 20 and not re.search(r'(\.jpeg|\.png|\.pdf|px\b)', cl, re.IGNORECASE):
                clean_sents.append(cl)

        # Extract candidate definitions & key statements from the student's actual text
        def_sents = [s for s in clean_sents if re.search(r'\b(is|are|means|defined as|represents|causes|produces|allows|uses)\b', s, re.IGNORECASE)]
        fact_1 = def_sents[0] if len(def_sents) > 0 else (clean_sents[0] if clean_sents else f"{topic} governs the core relationships in {subject}.")
        fact_2 = def_sents[1] if len(def_sents) > 1 else (clean_sents[1] if len(clean_sents) > 1 else f"Applying {topic} requires verifying the underlying conditions in {subject}.")
        fact_3 = clean_sents[2] if len(clean_sents) > 2 else f"Understanding {topic} helps solve real-world and examination problems in {subject}."

        # Shorten facts cleanly for MCQ options
        def _short(txt: str, limit: int = 125) -> str:
            return txt[:limit].rstrip(" ,;.") + ("..." if len(txt) > limit else "")

        questions_en = [
            {
                "id": "q1",
                "type": "conceptual",
                "difficulty": "easy",
                "question": f"Based on your study material on '{topic}', which statement accurately captures the core concept?",
                "options": [
                    _short(fact_1),
                    f"{topic} operates independently without any governing rules or relationships in {subject}.",
                    f"{topic} is only a formatting rule and has no conceptual role in {subject}.",
                    "None of the principles in the material affect real systems."
                ],
                "correctAnswerIndex": 0,
                "explanation": f"Directly from your notes on {topic}: {fact_1}",
                "commonMisconception": f"Treating {topic} as an isolated definition instead of connecting its core mechanism."
            },
            {
                "id": "q2",
                "type": "application",
                "difficulty": "medium",
                "question": f"When applying '{topic}' in {subject}, which principle from your notes must be kept in mind?",
                "options": [
                    "Ignore all boundary conditions and variable relationships.",
                    _short(fact_2),
                    "Skip conceptual reasoning and memorize unrelated equations.",
                    "Assume input parameters have zero effect on the outcome."
                ],
                "correctAnswerIndex": 1,
                "explanation": f"Your material highlights this key relationship: {fact_2}",
                "commonMisconception": "Overlooking the specific conditions under which the principle holds true."
            },
            {
                "id": "q3",
                "type": "conceptual",
                "difficulty": "hard",
                "question": f"Why is mastering '{topic}' important for solving deeper problems in {subject}?",
                "options": [
                    "It only applies to memorizing file names and headings.",
                    "It replaces the need to understand cause and effect.",
                    _short(fact_3),
                    "It contradicts all other topics in the same subject."
                ],
                "correctAnswerIndex": 2,
                "explanation": f"As established in your study material: {fact_3}",
                "commonMisconception": "Memorizing terms without understanding how the concept connects to problem solving."
            }
        ]

        # Translate ALL questions, options, explanations, and misconceptions in a batched call
        questions = questions_en
        if language != "en":
            try:
                flat_texts: List[str] = []
                for q in questions_en:
                    flat_texts.append(q["question"])
                    flat_texts.extend(q["options"])
                    flat_texts.append(q["explanation"])
                    flat_texts.append(q["commonMisconception"])
                tr_flat = translation_service.translate_batch(flat_texts, language)
                translated_qs = []
                pos = 0
                for q in questions_en:
                    tr_q = tr_flat[pos]; pos += 1
                    tr_opts = tr_flat[pos:pos + 4]; pos += 4
                    tr_exp = tr_flat[pos]; pos += 1
                    tr_misc = tr_flat[pos]; pos += 1
                    translated_qs.append({
                        "id": q["id"],
                        "type": q["type"],
                        "difficulty": q["difficulty"],
                        "question": tr_q,
                        "options": tr_opts,
                        "correctAnswerIndex": q["correctAnswerIndex"],
                        "explanation": tr_exp,
                        "commonMisconception": tr_misc,
                    })
                questions = translated_qs
            except Exception as e:
                print(f"Assessment translation warning ({language}): {e}")
                questions = questions_en

        return {
            "quizId": str(uuid.uuid4()),
            "topic": topic,
            "subject": subject,
            "language": language,
            "totalQuestions": len(questions),
            "questions": questions
        }

    def evaluate_quiz(
        self,
        user_id: str,
        topic: str,
        subject: str,
        questions: List[Dict[str, Any]],
        student_answers: Dict[str, Any],
        lesson_id: Optional[str] = None,
        language: str = "en"
    ) -> Dict[str, Any]:
        """Evaluates student answers, identifies misconceptions, and provides encouraging feedback in the chosen language."""
        total = len(questions)
        correct_count = 0
        detailed_results = []
        misconceptions_detected = []

        for q in questions:
            q_id = q["id"]
            selected_idx = student_answers.get(q_id)
            is_correct = (selected_idx == q.get("correctAnswerIndex"))

            if is_correct:
                correct_count += 1
            else:
                if q.get("commonMisconception"):
                    misconceptions_detected.append({
                        "questionId": q_id,
                        "questionText": q["question"],
                        "misconception": q["commonMisconception"],
                        "correction": q["explanation"]
                    })

            detailed_results.append({
                "questionId": q_id,
                "question": q["question"],
                "selected": selected_idx,
                "correctAnswer": q.get("correctAnswerIndex"),
                "isCorrect": is_correct,
                "explanation": q.get("explanation"),
                "misconception": q.get("commonMisconception") if not is_correct else None
            })

        score_percentage = int((correct_count / total) * 100) if total > 0 else 0

        if language == "kn":
            if score_percentage == 100:
                feedback = "ಅದ್ಭುತ ಪರಿಕಲ್ಪನಾ ತಿಳುವಳಿಕೆ! ನೀವು ಪ್ರತಿಯೊಂದು ತತ್ವವನ್ನು ಸ್ಪಷ್ಟವಾಗಿ ಗ್ರಹಿಸಿದ್ದೀರಿ."
                mastery_status = "mastered"
            elif score_percentage >= 60:
                feedback = "ತುಂಬಾ ಉತ್ತಮ ಸಾಧನೆ! ಮೂಲಭೂತ ತತ್ವಗಳನ್ನು ಚೆನ್ನಾಗಿ ಅರ್ಥಮಾಡಿಕೊಂಡಿದ್ದೀರಿ."
                mastery_status = "practicing"
            else:
                feedback = "ಯಾವುದೇ ಆತಂಕ ಬೇಡ! ತಪ್ಪುಗಳೇ ಕಲಿಕೆಯ ಮೊದಲ ಹೆಜ್ಜೆ. ಕಷ್ಟವಾದ ಪರಿಕಲ್ಪನೆಯನ್ನು ಮತ್ತೊಮ್ಮೆ ಸರಳವಾಗಿ ನೋಡೋಣ."
                mastery_status = "needs_revision"
        elif language == "te":
            if score_percentage == 100:
                feedback = "అద్భుతమైన అవగాహన! మీరు ప్రతి సూత్రాన్ని స్పష్టంగా నేర్చుకున్నారు."
                mastery_status = "mastered"
            elif score_percentage >= 60:
                feedback = "చాలా బాగా చేశారు! ప్రాథమిక అంశాలను బాగా అర్థం చేసుకున్నారు."
                mastery_status = "practicing"
            else:
                feedback = "ఆందోళన చెందకండి! తప్పులు నేర్చుకోవడానికి మొదటి అడుగు. మళ్ళీ సరళంగా నేర్చుకుందాం."
                mastery_status = "needs_revision"
        elif language == "hi":
            if score_percentage == 100:
                feedback = "शानदार समझ! आपने हर अवधारणा को बहुत स्पष्ट रूप से समझ लिया है।"
                mastery_status = "mastered"
            elif score_percentage >= 60:
                feedback = "बहुत बढ़िया प्रयास! आपने मुख्य सिद्धांतों को अच्छे से समझा है।"
                mastery_status = "practicing"
            else:
                feedback = "बिल्कुल चिंता न करें! गलतियाँ सीखने की पहली सीढ़ी हैं। आइए इसे फिर से आसान भाषा में समझें।"
                mastery_status = "needs_revision"
        else:
            if score_percentage == 100:
                feedback = "Outstanding conceptual clarity! You mastered every core principle tested here."
                mastery_status = "mastered"
            elif score_percentage >= 60:
                feedback = "Great progress! You grasped the fundamental ideas. Let's review the highlighted details to reach 100%."
                mastery_status = "practicing"
            else:
                feedback = "No worries at all! Mistakes are the best stepping stones in learning. Let's revisit this concept together."
                mastery_status = "needs_revision"

        assessment_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO assessments (id, user_id, lesson_id, topic, subject, score, total_questions, questions_json, answers_json, misconceptions_json, feedback, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            assessment_id, user_id, lesson_id, topic, subject, correct_count, total,
            json.dumps(questions), json.dumps(student_answers), json.dumps(misconceptions_detected),
            feedback, now
        ))

        cursor.execute("SELECT id, total_attempts, mastery_score FROM concept_mastery WHERE user_id = ? AND topic = ?", (user_id, topic))
        existing = cursor.fetchone()
        if existing:
            new_attempts = existing["total_attempts"] + 1
            blended_score = round((existing["mastery_score"] * 0.4) + (score_percentage * 0.6), 1)
            new_status = "mastered" if blended_score >= 80 else ("practicing" if blended_score >= 55 else "needs_revision")
            cursor.execute("""
            UPDATE concept_mastery SET mastery_score = ?, total_attempts = ?, status = ?, last_assessed = ? WHERE id = ?
            """, (blended_score, new_attempts, new_status, now, existing["id"]))
        else:
            cursor.execute("""
            INSERT INTO concept_mastery (id, user_id, subject, topic, mastery_score, total_attempts, status, last_assessed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (str(uuid.uuid4()), user_id, subject, topic, float(score_percentage), 1, mastery_status, now))

        for m in misconceptions_detected:
            cursor.execute("""
            INSERT INTO misconceptions (id, user_id, topic, misconception_text, correction_text, resolved, last_seen)
            VALUES (?, ?, ?, ?, ?, 0, ?)
            """, (str(uuid.uuid4()), user_id, topic, m["misconception"], m["correction"], now))

        conn.commit()
        conn.close()

        return {
            "assessmentId": assessment_id,
            "topic": topic,
            "score": correct_count,
            "totalQuestions": total,
            "percentage": score_percentage,
            "status": mastery_status,
            "feedback": feedback,
            "detailedResults": detailed_results,
            "misconceptions": misconceptions_detected
        }


assessment_service = AssessmentService()
