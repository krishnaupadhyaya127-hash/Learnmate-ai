import json
import uuid
import httpx
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from backend.config import GEMINI_API_KEY, GEMINI_MODEL
from backend.database import get_connection

class AssessmentService:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.model = GEMINI_MODEL

    def generate_quiz(self, topic: str, subject: str, language: str = "en") -> Dict[str, Any]:
        """Generates conceptual, multi-choice, and application-based questions in the chosen language."""
        if self.api_key and len(self.api_key.strip()) > 5:
            try:
                return self._generate_with_gemini(topic, subject, language)
            except Exception:
                return self._generate_pedagogical_quiz(topic, subject, language)
        else:
            return self._generate_pedagogical_quiz(topic, subject, language)

    def _generate_with_gemini(self, topic: str, subject: str, language: str) -> Dict[str, Any]:
        lang_name = "Kannada" if language == "kn" else "Hindi" if language == "hi" else "Telugu" if language == "te" else "English"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        prompt = f"""Generate a 3-question adaptive conceptual quiz for students in India.
Topic: {topic}
Subject: {subject}
Language: {lang_name} ({language})

CRITICAL: All questions, options, explanations, and common misconceptions MUST BE IN {lang_name} ({language})!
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

    def _generate_pedagogical_quiz(self, topic: str, subject: str, language: str) -> Dict[str, Any]:
        t_low = topic.lower()

        # ================= KANNADA QUIZ =================
        if language == "kn":
            if "newton" in t_low or "motion" in t_low or "force" in t_low:
                questions = [
                    {
                        "id": "q1",
                        "type": "conceptual",
                        "difficulty": "medium",
                        "question": "ನ್ಯೂಟನ್‌ನ ಮೂರನೇ ನಿಯಮದ ಪ್ರಕಾರ, ಕ್ರಿಯೆ ಮತ್ತು ಪ್ರತಿಕ್ರಿಯೆ ಬಲಗಳು ಒಂದನ್ನೊಂದು ಏಕೆ ರದ್ದುಪಡಿಸುವುದಿಲ್ಲ?",
                        "options": [
                            "ಏಕೆಂದರೆ ಅವು ಎರಡು ಪ್ರತ್ಯೇಕ ಕಾಯಗಳ (different bodies) ಮೇಲೆ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತವೆ",
                            "ಏಕೆಂದರೆ ಕ್ರಿಯೆಯು ಪ್ರತಿಕ್ರಿಯೆಗಿಂತ ಮೊದಲೇ ನಡೆಯುತ್ತದೆ",
                            "ಏಕೆಂದರೆ ಕ್ರಿಯೆಯ ಬಲವು ಪ್ರತಿಕ್ರಿಯೆಗಿಂತ ಯಾವಾಗಲೂ ಶಕ್ತಿಯುತವಾಗಿರುತ್ತದೆ",
                            "ಏಕೆಂದರೆ ಒಂದು ಗುರುತ್ವಾಕರ್ಷಣಾ ಬಲ ಮತ್ತು ಇನ್ನೊಂದು ಘರ್ಷಣಾ ಬಲ"
                        ],
                        "correctAnswerIndex": 0,
                        "explanation": "ಕ್ರಿಯೆ ಮತ್ತು ಪ್ರತಿಕ್ರಿಯೆ ಬಲಗಳು ಒಂದೇ ಕಾಯದ ಮೇಲಲ್ಲ, ಎರಡು ವಿಭಿನ್ನ ವಸ್ತುಗಳ ಮೇಲೆ ವರ್ತಿಸುವುದರಿಂದ ಅವು ಪರಸ್ಪರ ರದ್ದಾಗಲು ಸಾಧ್ಯವಿಲ್ಲ.",
                        "commonMisconception": "ಸಮನಾದ ಮತ್ತು ವಿರುದ್ಧ ಬಲಗಳು ಎಂದರೆ ಸದಿಶ ರದ್ದಾಗುತ್ತವೆ ಎಂದು ಭಾವಿಸುವುದು; ಆದರೆ ಅವು ಒಂದೇ ಕಾಯದ ಮೇಲಿದ್ದಾಗ ಮಾತ್ರ ರದ್ದಾಗುತ್ತವೆ!"
                    },
                    {
                        "id": "q2",
                        "type": "application",
                        "difficulty": "medium",
                        "question": "ವೇಗವಾಗಿ ಬರುವ ಕ್ರಿಕೆಟ್ ಚೆಂಡನ್ನು ಕ್ಯಾಚ್ ಹಿಡಿಯುವಾಗ ಫೀಲ್ಡರ್ ಕೈಗಳನ್ನು ಹಿಂದಕ್ಕೆ ಎಳೆಯುತ್ತಾರೆ. ಯಾವ ವೈಜ್ಞಾನಿಕ ತತ್ವದಿಂದ ಕೈಗೆ ನೋವಾಗುವುದು ತಪ್ಪುತ್ತದೆ?",
                        "options": [
                            "ಸಂಪರ್ಕ ಸಮಯವನ್ನು (Δt) ಹೆಚ್ಚಿಸುವುದರಿಂದ ಕೈ ಮೇಲೆ ಬೀಳುವ ಆಘಾತದ ಬಲ (F = Δp/Δt) ಕಡಿಮೆಯಾಗುತ್ತದೆ",
                            "ಇದು ಚೆಂಡಿನ ಒಟ್ಟು ಸಂವೇಗವನ್ನು ವೇಗವಾಗಿ ಶೂನ್ಯಗೊಳಿಸುತ್ತದೆ",
                            "ಇದು ಚೆಂಡಿನ ದ್ರವ್ಯರಾಶಿಯನ್ನು ಕಡಿಮೆ ಮಾಡುತ್ತದೆ",
                            "ಇದು ಗಾಳಿಯ ಘರ್ಷಣೆಯನ್ನು ಸಂಪೂರ್ಣವಾಗಿ ಇಲ್ಲವಾಗಿಸುತ್ತದೆ"
                        ],
                        "correctAnswerIndex": 0,
                        "explanation": "ಸಮಯವನ್ನು ಹೆಚ್ಚಿಸುವುದರಿಂದ ಸಂವೇಗ ಬದಲಾವಣೆಯ ದರ (ಆಘಾತ ಬಲ) ಗಣನೀಯವಾಗಿ ಕಡಿಮೆಯಾಗುತ್ತದೆ.",
                        "commonMisconception": "ಕೈಗಳನ್ನು ಹಿಂದಕ್ಕೆ ಎಳೆಯುವುದರಿಂದ ಒಟ್ಟು ಸಂವೇಗ ಬದಲಾವಣೆ (Δp) ಕಡಿಮೆಯಾಗುತ್ತದೆ ಎಂದು ತಪ್ಪಾಗಿ ತಿಳಿದುಕೊಳ್ಳುವುದು."
                    },
                    {
                        "id": "q3",
                        "type": "conceptual",
                        "difficulty": "hard",
                        "question": "F = ma ಸೂತ್ರದಲ್ಲಿ, ಪ್ರಯೋಗಿಸಲಾದ ಬಲವನ್ನು ಅರ್ಧಕ್ಕೆ ಇಳಿಸಿ (F/2) ಮತ್ತು ದ್ರವ್ಯರಾಶಿಯನ್ನು ದ್ವಿಗುಣಗೊಳಿಸಿದರೆ (2m), ವೇಗೋತ್ಕರ್ಷವು (a) ಏನಾಗುತ್ತದೆ?",
                        "options": [
                            "ವೇಗೋತ್ಕರ್ಷವು ಮೂಲ ಮೌಲ್ಯದ 1/4 ರಷ್ಟಾಗುತ್ತದೆ (ಒಂದು ನಾಲ್ಕಾಂಶ)",
                            "ವೇಗೋತ್ಕರ್ಷವು ದ್ವಿಗುಣಗೊಳ್ಳುತ್ತದೆ",
                            "ವೇಗೋತ್ಕರ್ಷವು ಮೊದಲಿನಂತೆಯೇ ಬದಲಾಗದೆ ಇರುತ್ತದೆ",
                            "ವೇಗೋತ್ಕರ್ಷವು ಅರ್ಧದಷ್ಟಾಗುತ್ತದೆ"
                        ],
                        "correctAnswerIndex": 0,
                        "explanation": "a = F / m. ಇಲ್ಲಿ F' = F/2 ಮತ್ತು m' = 2m ಆದಾಗ, a' = (F/2)/(2m) = F / (4m) = a/4.",
                        "commonMisconception": "ವ್ಯಸ್ತಾನುಪಾತದ ಸಂಬಂಧವನ್ನು ಲೆಕ್ಕಿಸದೆ ಕೇವಲ ಅರ್ಧವಾಗುತ್ತದೆ ಎಂದು ಊಹಿಸುವುದು."
                    }
                ]
            else: # General topic Kannada
                questions = [
                    {
                        "id": "q1",
                        "type": "conceptual",
                        "difficulty": "medium",
                        "question": f"{topic} ಪರಿಕಲ್ಪನೆಯ ಮೂಲಭೂತ ವೈಜ್ಞಾನಿಕ ತತ್ವ ಯಾವುದು?",
                        "options": [
                            f"{subject} ವಿಷಯದಲ್ಲಿ ಕಾರಣ ಮತ್ತು ಪರಿಣಾಮದ ನಡುವಿನ ನೇರ ಸಂಬಂಧವನ್ನು ಸ್ಥಾಪಿಸುವುದು",
                            "ಸೂತ್ರಗಳನ್ನು ಕೇವಲ ಕಂಠಪಾಠ ಮಾಡುವುದು",
                            "ಗಡಿ ಷರತ್ತುಗಳನ್ನು ಕಡೆಗಣಿಸುವುದು",
                            "ಎಲ್ಲಾ ಪರಿಮಾಣಗಳು ಸ್ವತಂತ್ರವಾಗಿವೆ ಎಂದು ಊಹಿಸುವುದು"
                        ],
                        "correctAnswerIndex": 0,
                        "explanation": f"{subject} ನಲ್ಲಿ {topic} ಅನ್ನು ನಿಜವಾಗಿ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಲು ಅದರ ಮೂಲ ನಿಯಮಗಳನ್ನು ಅರಿಯಬೇಕು.",
                        "commonMisconception": "ಪರಿಕಲ್ಪನೆಯ ಆಳವಾದ ತಿಳುವಳಿಕೆ ಇಲ್ಲದೆ ಕೇವಲ ಪರೀಕ್ಷೆಗಾಗಿ ಸೂತ್ರಗಳನ್ನು ಬಾಯಿಪಾಠ ಮಾಡುವುದು."
                    }
                ]

        # ================= TELUGU QUIZ =================
        elif language == "te":
            questions = [
                {
                    "id": "q1",
                    "type": "conceptual",
                    "difficulty": "medium",
                    "question": "న్యూటన్ మూడవ నియమంలోని చర్య మరియు ప్రతిచర్య బలాలు ఒకదానికొకటి ఎందుకు రద్దు కావు?",
                    "options": [
                        "ఎందుకంటే అవి రెండు వేర్వేరు వస్తువులపై పనిచేస్తాయి",
                        "ఎందుకంటే చర్య ప్రతిచర్య కంటే ముందు జరుగుతుంది",
                        "ఎందుకంటే చర్య బలం ఎల్లప్పుడూ బలంగా ఉంటుంది",
                        "ఎందుకంటే ఒకటి గురుత్వాకర్షణ మరియు మరొకటి ఘర్షణ"
                    ],
                    "correctAnswerIndex": 0,
                    "explanation": "చర్య మరియు ప్రతిచర్య బలాలు రెండు వేర్వేరు వస్తువులపై పనిచేస్తాయి కాబట్టి అవి ఒకదానికొకటి రద్దు కావు.",
                    "commonMisconception": "సమాన మరియు వ్యతిరేక బలాలు ఎల్లప్పుడూ రద్దు అవుతాయని అనుకోవడం."
                },
                {
                    "id": "q2",
                    "type": "application",
                    "difficulty": "medium",
                    "question": "క్రికెట్ క్యాచ్ పట్టేటప్పుడు ఫీల్డర్ చేతులను వెనక్కి ఎందుకు లాగుతాడు?",
                    "options": [
                        "సమయం (Δt) పెరగడం వల్ల చేతిపై పడే బలం (F = Δp/Δt) తగ్గుతుంది",
                        "బంతి ద్రవ్యరాశి తగ్గుతుంది",
                        "బంతి వేగం పెరుగుతుంది",
                        "ఘర్షణ పూర్తిగా పోతుంది"
                    ],
                    "correctAnswerIndex": 0,
                    "explanation": "సమయం పెంచడం వల్ల సంవేగ మార్పు రేటు తగ్గి చేతికి గాయం కాదు.",
                    "commonMisconception": "చేతులు వెనక్కి లాగడం వల్ల బంతి వేగం శూన్యం కాదని అనుకోవడం."
                }
            ]

        # ================= HINDI QUIZ =================
        elif language == "hi":
            questions = [
                {
                    "id": "q1",
                    "type": "conceptual",
                    "difficulty": "medium",
                    "question": "न्यूटन के तीसरे नियम के अनुसार क्रिया और प्रतिक्रिया बल एक-दूसरे को निरस्त (cancel) क्यों नहीं करते?",
                    "options": [
                        "क्योंकि वे दो अलग-अलग वस्तुओं पर कार्य करते हैं",
                        "क्योंकि क्रिया प्रतिक्रिया से पहले होती है",
                        "क्योंकि क्रिया बल हमेशा अधिक शक्तिशाली होता है",
                        "क्योंकि एक गुरुत्वाकर्षण बल है और दूसरा घर्षण बल"
                    ],
                    "correctAnswerIndex": 0,
                    "explanation": "क्रिया और प्रतिक्रिया बल दो अलग-अलग निकायों पर कार्य करते हैं, इसलिए वे एक ही वस्तु पर कभी निरस्त नहीं होते।",
                    "commonMisconception": "यह मानना कि समान और विपरीत बल स्वतः ही एक-दूसरे को समाप्त कर देते हैं।"
                },
                {
                    "id": "q2",
                    "type": "application",
                    "difficulty": "medium",
                    "question": "क्रिकेटर गेंद पकड़ते समय हाथ पीछे की ओर क्यों खींचता है?",
                    "options": [
                        "समय (Δt) बढ़ जाता है, जिससे हाथों पर लगने वाला आवेगी बल (F = Δp/Δt) कम हो जाता है",
                        "गेंद का द्रव्यमान कम हो जाता है",
                        "गेंद की दिशा बदल जाती है",
                        "घर्षण समाप्त हो जाता है"
                    ],
                    "correctAnswerIndex": 0,
                    "explanation": "हाथ पीछे खींचने से संवेग परिवर्तन की दर घट जाती है, जिससे चोट नहीं लगती।",
                    "commonMisconception": "यह सोचना कि कुल संवेग में बदलाव कम हो जाता है।"
                }
            ]

        # ================= ENGLISH QUIZ =================
        else:
            questions = [
                {
                    "id": "q1",
                    "type": "conceptual",
                    "difficulty": "medium",
                    "question": "Why don't Newton's third law action and reaction forces cancel each other out?",
                    "options": [
                        "Because they act on two different bodies",
                        "Because action occurs before reaction",
                        "Because action is always stronger than reaction",
                        "Because one force is gravitational and the other is friction"
                    ],
                    "correctAnswerIndex": 0,
                    "explanation": "Action and reaction forces act on two separate bodies, so they can never cancel each other out on a single object.",
                    "commonMisconception": "Believing equal and opposite forces automatically cancel out, ignoring that vector cancellation only applies to forces acting on the SAME body."
                },
                {
                    "id": "q2",
                    "type": "application",
                    "difficulty": "medium",
                    "question": "A cricket player pulls their hands backward while catching a fast cricket ball. Which physical principle explains why this reduces injury?",
                    "options": [
                        "It increases the contact time (Δt), thereby reducing the impulsive impact force (F = Δp / Δt)",
                        "It decreases the momentum of the ball to zero faster",
                        "It reverses the direction of the ball's mass",
                        "It eliminates friction completely"
                    ],
                    "correctAnswerIndex": 0,
                    "explanation": "By moving hands back, contact time Δt increases. For a fixed momentum change, the impulsive force F = Δp / Δt decreases, protecting the hands.",
                    "commonMisconception": "Thinking that pulling hands reduces total momentum change; only the rate of change is reduced."
                },
                {
                    "id": "q3",
                    "type": "conceptual",
                    "difficulty": "hard",
                    "question": "If a constant net force F is applied to mass m, and then mass is doubled while force is halved, what happens to acceleration?",
                    "options": [
                        "Acceleration becomes 1/4 of its original value",
                        "Acceleration doubles",
                        "Acceleration stays exactly the same",
                        "Acceleration becomes 1/2 of its original value"
                    ],
                    "correctAnswerIndex": 0,
                    "explanation": "From F = ma, a = F / m. If F' = F/2 and m' = 2m, then a' = (F/2) / (2m) = F / (4m) = a / 4.",
                    "commonMisconception": "Confusing inverse proportionalities or failing to combine both changes."
                }
            ]

        quiz_id = str(uuid.uuid4())
        return {
            "quizId": quiz_id,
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

        # Multilingual encouraging feedback
        if language == "kn":
            if score_percentage == 100:
                feedback = "ಅದ್ಭುತ ಪರಿಕಲ್ಪನಾ ತಿಳುವಳಿಕೆ! ನೀವು ಪ್ರತಿಯೊಂದು ತತ್ವವನ್ನು ಸ್ಪಷ್ಟವಾಗಿ ಗ್ರಹಿಸಿದ್ದೀರಿ."
                mastery_status = "mastered"
            elif score_percentage >= 60:
                feedback = "ತುಂಬಾ ಉತ್ತಮ ಸಾಧನೆ! ಮೂಲಭೂತ ತತ್ವಗಳನ್ನು ಚೆನ್ನಾಗಿ ಅರ್ಥಮಾಡಿಕೊಂಡಿದ್ದೀರಿ. ಕೆಲವೊಂದು ಸೂಕ್ಷ್ಮ ಅಂಶಗಳನ್ನು ಪುನರಾವರ್ತಿಸಿದರೆ ಸಂಪೂರ್ಣ ಪರಿಣತರಾಗುತ್ತೀರಿ."
                mastery_status = "practicing"
            else:
                feedback = "ಯಾವುದೇ ಆತಂಕ ಬೇಡ! ತಪ್ಪುಗಳೇ ಕಲಿಕೆಯ ಮೊದಲ ಹೆಜ್ಜೆ. ಕಷ್ಟವಾದ ಪರಿಕಲ್ಪನೆಯನ್ನು ಮತ್ತೊಮ್ಮೆ ಸರಳವಾಗಿ ನೋಡೋಣ."
                mastery_status = "needs_revision"
        elif language == "te":
            if score_percentage == 100:
                feedback = "అద్భుతమైన అవగాహన! మీరు ప్రతి విషయాన్ని స్పష్టంగా అర్థం చేసుకున్నారు."
                mastery_status = "mastered"
            elif score_percentage >= 60:
                feedback = "చాలా బాగుంది! ప్రాథమిక విషయాలపై మంచి పట్టు సాధించారు."
                mastery_status = "practicing"
            else:
                feedback = "భయం లేదు! తప్పుల ద్వారానే ఎక్కువ నేర్చుకుంటాము."
                mastery_status = "needs_revision"
        elif language == "hi":
            if score_percentage == 100:
                feedback = "शानदार प्रदर्शन! आपने सभी सिद्धांतों को पूरी स्पष्टता से समझ लिया है।"
                mastery_status = "mastered"
            elif score_percentage >= 60:
                feedback = "बहुत अच्छा प्रयास! आपकी बुनियादी समझ मजबूत है।"
                mastery_status = "practicing"
            else:
                feedback = "कोई चिंता की बात नहीं! गलतियां ही सीखने की सीढ़ियां हैं।"
                mastery_status = "needs_revision"
        else:
            if score_percentage == 100:
                feedback = "Outstanding mastery! You have a crystal-clear conceptual understanding."
                mastery_status = "mastered"
            elif score_percentage >= 60:
                feedback = "Well done! You have a solid grasp on the fundamentals. A quick review of the tricky points will make you invincible."
                mastery_status = "practicing"
            else:
                feedback = "No worries at all! Mistakes are the best stepping stones to real learning. Let's review the tricky concepts."
                mastery_status = "needs_revision"

        assessment_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        # Database persistence
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO assessments (id, user_id, lesson_id, topic, subject, score, total_questions, questions_json, answers_json, misconceptions_json, feedback, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            assessment_id,
            user_id,
            lesson_id,
            topic,
            subject,
            correct_count,
            total,
            json.dumps(questions),
            json.dumps(student_answers),
            json.dumps(misconceptions_detected),
            feedback,
            created_at
        ))

        # Update Concept Mastery
        cursor.execute("SELECT * FROM concept_mastery WHERE user_id = ? AND topic = ?", (user_id, topic))
        existing_mastery = cursor.fetchone()
        if existing_mastery:
            prev_score = existing_mastery["mastery_score"]
            attempts = existing_mastery["total_attempts"] + 1
            new_score = round((prev_score * 0.4) + (score_percentage * 0.6), 1)
            cursor.execute("""
            UPDATE concept_mastery
            SET mastery_score = ?, total_attempts = ?, status = ?, last_assessed = ?
            WHERE user_id = ? AND topic = ?
            """, (new_score, attempts, mastery_status, created_at, user_id, topic))
        else:
            cursor.execute("""
            INSERT INTO concept_mastery (id, user_id, subject, topic, mastery_score, total_attempts, status, last_assessed)
            VALUES (?, ?, ?, ?, ?, 1, ?, ?)
            """, (str(uuid.uuid4()), user_id, subject, topic, float(score_percentage), mastery_status, created_at))

        # Save identified misconceptions
        for m in misconceptions_detected:
            cursor.execute("""
            INSERT INTO misconceptions (id, user_id, topic, misconception_text, correction_text, last_seen)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (str(uuid.uuid4()), user_id, topic, m["misconception"], m["correction"], created_at))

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
            "language": language,
            "detailedResults": detailed_results,
            "misconceptions": misconceptions_detected
        }

assessment_service = AssessmentService()
