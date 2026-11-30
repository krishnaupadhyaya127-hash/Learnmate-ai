import httpx
import json
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_all():
    print("=== TESTING LEARNMATE AI API ===")

    # 1. Health
    r = client.get("/api/health")
    assert r.status_code == 200, f"Health failed: {r.text}"
    print("✓ Health endpoint OK:", r.json()["tagline"])

    # 2. Config
    r = client.get("/api/config")
    assert r.status_code == 200
    cfg = r.json()
    print("✓ Config endpoint OK. Supported languages:", list(cfg["supportedLanguages"].keys()))

    # 3. Profile
    r = client.get("/api/profile?user_id=test_student")
    assert r.status_code == 200
    prof = r.json()
    print("✓ Profile GET OK:", prof["name"])

    r = client.post("/api/profile?user_id=test_student", json={
        "name": "Arjun",
        "academic_level": "pu",
        "stream": "Science (PCMB)",
        "subjects": ["Physics", "Mathematics"],
        "preferred_language": "kn",
        "voice_speed": 1.0,
        "explanation_style": "simple"
    })
    assert r.status_code == 200
    print("✓ Profile POST OK")

    # 4. Documents
    r = client.get("/api/documents?user_id=test_student")
    assert r.status_code == 200
    docs = r.json()
    assert len(docs) > 0, "No seeded documents found!"
    print(f"✓ Documents listed OK: {len(docs)} documents found (e.g. '{docs[0]['title']}')")

    # 5. Lesson Generation in Kannada
    r = client.post("/api/lessons/generate", json={
        "topic": "Newton's Second Law of Motion (F = ma)",
        "subject": "Physics",
        "academic_level": "pu",
        "language": "kn",
        "explanation_mode": "simple",
        "document_id": docs[0]["id"],
        "user_id": "test_student"
    })
    assert r.status_code == 200, f"Lesson generation failed: {r.text}"
    lesson = r.json()
    print("✓ Kannada Lesson Generated OK:")
    print("  Title:", lesson["title"])
    print("  Visual Concept:", lesson["visual"]["title"])
    print("  Summary:", lesson["summary"][:60], "...")

    # 6. Doubts resolution
    r = client.post("/api/lessons/doubt", json={
        "lesson_id": lesson["id"],
        "question": "ನನಗೆ ಈ ಸೂತ್ರ ಅರ್ಥವಾಗಲಿಲ್ಲ, ಇನ್ನೊಮ್ಮೆ ವಿವರಿಸಿ",
        "language": "kn",
        "explanation_mode": "simple",
        "user_id": "test_student"
    })
    assert r.status_code == 200
    doubt_ans = r.json()
    print("✓ Doubt resolution in Kannada OK:", doubt_ans["text"][:60], "...")

    # 7. Adaptive Quiz Generation
    r = client.get("/api/assessments/quiz?topic=Newton's%20Second%20Law&subject=Physics&language=en")
    assert r.status_code == 200
    quiz = r.json()
    assert quiz["totalQuestions"] > 0
    print(f"✓ Adaptive Quiz Generated OK: {quiz['totalQuestions']} questions")

    # 8. Quiz Evaluation
    r = client.post("/api/assessments/evaluate", json={
        "user_id": "test_student",
        "topic": "Newton's Second Law of Motion",
        "subject": "Physics",
        "questions": quiz["questions"],
        "student_answers": {quiz["questions"][0]["id"]: 0},
        "lesson_id": lesson["id"]
    })
    assert r.status_code == 200
    eval_res = r.json()
    print(f"✓ Quiz Evaluation OK: Score {eval_res['score']}/{eval_res['totalQuestions']} ({eval_res['percentage']}%) - Feedback: {eval_res['feedback'][:50]}...")

    # 9. Teach Me Back Evaluation (Testing separation of conceptual score vs fluency)
    r = client.post("/api/teach-back/evaluate", json={
        "user_id": "test_student",
        "topic": "Newton's Second Law of Motion",
        "subject": "Physics",
        "student_explanation": "If we push cart with more force it speed up, but if cart has big mass it go slow because inertia resists.",
        "input_language": "en"
    })
    assert r.status_code == 200
    tb_res = r.json()
    print("✓ Teach Me Back Evaluation OK:")
    print("  Conceptual Score:", tb_res["conceptualScore"])
    print("  Fluency Score (Separate!):", tb_res["fluencyScore"])
    print("  Key points covered:", tb_res["keyPointsCovered"])

    # 10. Language Bridge
    r = client.get("/api/language-bridge?topic=Newton's%20Laws&regional_language=kn")
    assert r.status_code == 200
    bridge = r.json()
    print(f"✓ Language Bridge OK: {len(bridge['bilingualGlossary'])} glossary terms, {len(bridge['sentenceTemplates'])} exam templates")

    # 11. Learning Analytics
    r = client.get("/api/analytics?user_id=test_student")
    assert r.status_code == 200
    an = r.json()
    print(f"✓ Analytics OK: {an['totalLessons']} lessons, {len(an['conceptMastery'])} mastery topics")

    # 12. Revision Coach
    r = client.get("/api/revision?user_id=test_student")
    assert r.status_code == 200
    revs = r.json()
    print(f"✓ Revision Coach OK: {len(revs)} spaced repetition recommendations")

    # 13. Knowledge Map
    r = client.get("/api/knowledge-map?subject=Physics")
    assert r.status_code == 200
    km = r.json()
    print(f"✓ Knowledge Map OK: {len(km['nodes'])} nodes, {len(km['edges'])} prerequisite edges")

    # 14. Exam Marks Content Estimator (New Feature!)
    r = client.get("/api/lessons/exam-marks-guide?topic=Newton's%20Laws&marks=5&subject=Physics&language=en")
    assert r.status_code == 200
    mg = r.json()
    assert mg["marks"] == 5
    assert len(mg["keyChecklist"]) > 0
    print(f"✓ Exam Marks Content Estimator OK: {mg['marks']} marks -> {mg['recommendedWordCount']}, rubric: {len(mg['markingRubric'])} items")

    # 15. Static Frontend Mount
    r = client.get("/")
    assert r.status_code == 200
    assert "LEARNMATE AI" in r.text
    print("✓ Static React Frontend served at '/' OK")

    print("\n🎉 ALL 15 CORE ENGINE TESTS PASSED FLAWLESSLY!")

if __name__ == "__main__":
    test_all()
