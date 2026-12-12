import os
import re
import json
import uuid
import hashlib
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.config import SUPPORTED_LANGUAGES, SUPPORTED_TRACKS, EXPLANATION_MODES, GEMINI_API_KEY
from backend.database import get_connection, init_db
from backend.services.document_service import document_service
from backend.services.ai_teaching_service import ai_teaching_service
from backend.services.visual_service import visual_service
from backend.services.assessment_service import assessment_service
from backend.services.teach_back_service import teach_back_service
from backend.services.language_bridge_service import language_bridge_service
from backend.services.learning_analytics_service import learning_analytics_service
from backend.services.revision_service import revision_service
from backend.services.knowledge_map_service import knowledge_map_service
from backend.services.speech_service import speech_service
from backend.services.marks_guide_service import marks_guide_service
from backend.services.vector_store_service import vector_store_service
from backend.services.embedding_service import embedding_service

init_db()

app = FastAPI(
    title="LEARNMATE AI API",
    description="Multilingual, Voice-First, Visual AI Personal Learning Platform — Learn Without Fear.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------- Models -----------------
class ProfileRequest(BaseModel):
    name: str
    academic_level: str # school, pu, degree
    stream: str
    subjects: List[str] = []
    preferred_language: str = "en"
    voice_speed: float = 1.0
    explanation_style: str = "simple"

class LessonGenerateRequest(BaseModel):
    topic: str
    subject: str = "Physics"
    academic_level: str = "pu"
    language: str = "en"
    explanation_mode: str = "simple"
    document_id: Optional[str] = None
    user_id: str = "guest"

class DoubtRequest(BaseModel):
    lesson_id: str
    question: str
    language: str = "en"
    explanation_mode: str = "simple"
    user_id: str = "guest"

class QuizEvaluateRequest(BaseModel):
    user_id: str = "guest"
    topic: str
    subject: str
    questions: List[Dict[str, Any]]
    student_answers: Dict[str, Any]
    lesson_id: Optional[str] = None
    language: str = "en"

class TeachBackRequest(BaseModel):
    user_id: str = "guest"
    topic: str
    subject: str
    student_explanation: str
    input_language: str = "en"
    document_id: Optional[str] = None

class ApiKeyRequest(BaseModel):
    api_key: str

class TTSRequest(BaseModel):
    text: str
    language: str = "en"
    speed: float = 1.0
    voice_gender: str = "female"

class RegisterRequest(BaseModel):
    name: str
    mobile_number: str
    academic_level: str = "pu"
    preferred_language: str = "en"

class LoginRequest(BaseModel):
    mobile_number: str

def _normalize_and_validate_mobile(raw_mobile: str) -> str:
    digits = re.sub(r'\D', '', raw_mobile or '')
    # Handle +91 prefix if 12 digits starting with 91
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) != 10 or digits[0] not in "6789":
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid 10-digit Indian mobile number (starting with 6, 7, 8, or 9)."
        )
    return digits

def _hash_mobile(digits: str) -> str:
    return hashlib.sha256(f"learnmate_salt_v1:{digits}".encode("utf-8")).hexdigest()

def _mask_mobile(digits: str) -> str:
    return f"******{digits[-4:]}"

# ----------------- Endpoints -----------------

@app.get("/api/health")
def health():
    return {
        "status": "online",
        "service": "LEARNMATE AI",
        "tagline": "LEARN WITHOUT FEAR. Your language. Your pace. Your understanding.",
        "geminiConfigured": ai_teaching_service.is_gemini_active()
    }

@app.get("/api/config")
def get_platform_config():
    return {
        "supportedLanguages": SUPPORTED_LANGUAGES,
        "supportedTracks": SUPPORTED_TRACKS,
        "explanationModes": EXPLANATION_MODES,
        "aiProvider": "Google Gemini" if ai_teaching_service.is_gemini_active() else "Built-in Pedagogical Intelligence (Mock/Dev Fallback - Add GEMINI_API_KEY for live LLM)"
    }

# --- Student Authentication & Registration ---
@app.post("/api/auth/register")
def register_student(req: RegisterRequest):
    clean_name = (req.name or "").strip()
    if len(clean_name) < 2:
        raise HTTPException(status_code=400, detail="Please enter your full name (at least 2 characters).")

    digits = _normalize_and_validate_mobile(req.mobile_number)
    m_hash = _hash_mobile(digits)
    m_masked = _mask_mobile(digits)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_profiles WHERE mobile_hash = ?", (m_hash,))
    existing = cursor.fetchone()
    if existing:
        conn.close()
        raise HTTPException(
            status_code=409,
            detail="An account with this mobile number already exists. Please use Sign In to continue to your account."
        )

    user_id = f"stu_{uuid.uuid4().hex[:12]}"
    now = datetime.now(timezone.utc).isoformat()
    level = req.academic_level if req.academic_level in ("school", "pu", "degree") else "pu"
    lang = req.preferred_language if req.preferred_language in SUPPORTED_LANGUAGES else "en"
    default_stream = "General" if level == "school" else ("Science (PCMB)" if level == "pu" else "Engineering")
    default_subjects = ["Mathematics", "Science"] if level == "school" else (["Physics", "Mathematics", "Chemistry"] if level == "pu" else ["Computer Science", "Mathematics"])

    cursor.execute("""
    INSERT INTO student_profiles (id, name, mobile_hash, mobile_masked, academic_level, stream, subjects, preferred_language, voice_speed, explanation_style, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        clean_name,
        m_hash,
        m_masked,
        level,
        default_stream,
        json.dumps(default_subjects),
        lang,
        1.0,
        "simple",
        now,
        now
    ))
    conn.commit()
    conn.close()

    return {
        "status": "registered",
        "profile": {
            "id": user_id,
            "name": clean_name,
            "mobile_masked": m_masked,
            "academic_level": level,
            "stream": default_stream,
            "subjects": default_subjects,
            "preferred_language": lang,
            "voice_speed": 1.0,
            "explanation_style": "simple",
            "isOnboarded": True
        }
    }

@app.post("/api/auth/login")
def login_student(req: LoginRequest):
    digits = _normalize_and_validate_mobile(req.mobile_number)
    m_hash = _hash_mobile(digits)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_profiles WHERE mobile_hash = ?", (m_hash,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="No account found with this mobile number. Please register first."
        )

    return {
        "status": "authenticated",
        "profile": {
            "id": row["id"],
            "name": row["name"],
            "mobile_masked": row["mobile_masked"],
            "academic_level": row["academic_level"],
            "stream": row["stream"],
            "subjects": json.loads(row["subjects"]) if row["subjects"] else [],
            "preferred_language": row["preferred_language"],
            "voice_speed": row["voice_speed"],
            "explanation_style": row["explanation_style"],
            "isOnboarded": True
        }
    }

# --- Student Profile ---
@app.get("/api/profile")
def get_profile(user_id: str = "guest"):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_profiles WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return {
            "id": user_id,
            "name": "Arjun",
            "academic_level": "pu",
            "stream": "Science (PCMB)",
            "subjects": ["Physics", "Mathematics", "Chemistry"],
            "preferred_language": "kn",
            "voice_speed": 1.0,
            "explanation_style": "simple",
            "isOnboarded": False
        }

    return {
        "id": row["id"],
        "name": row["name"],
        "mobile_masked": row["mobile_masked"] if "mobile_masked" in row.keys() else None,
        "academic_level": row["academic_level"],
        "stream": row["stream"],
        "subjects": json.loads(row["subjects"]) if row["subjects"] else [],
        "preferred_language": row["preferred_language"],
        "voice_speed": row["voice_speed"],
        "explanation_style": row["explanation_style"],
        "isOnboarded": True
    }

@app.post("/api/profile")
def save_profile(req: ProfileRequest, user_id: str = "guest"):
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now(timezone.utc).isoformat()
    cursor.execute("SELECT mobile_hash, mobile_masked, created_at FROM student_profiles WHERE id = ?", (user_id,))
    existing = cursor.fetchone()
    m_hash = existing["mobile_hash"] if existing else None
    m_masked = existing["mobile_masked"] if existing else None
    created_at = existing["created_at"] if existing else now

    cursor.execute("""
    INSERT OR REPLACE INTO student_profiles (id, name, mobile_hash, mobile_masked, academic_level, stream, subjects, preferred_language, voice_speed, explanation_style, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        req.name,
        m_hash,
        m_masked,
        req.academic_level,
        req.stream,
        json.dumps(req.subjects),
        req.preferred_language,
        req.voice_speed,
        req.explanation_style,
        created_at,
        now
    ))
    conn.commit()
    conn.close()
    return {"status": "success", "user_id": user_id}

# --- Documents ---
@app.get("/api/documents")
def list_documents(user_id: str = "guest"):
    return document_service.list_documents(user_id)

@app.get("/api/documents/{doc_id}")
def get_document(doc_id: str, user_id: Optional[str] = None):
    doc = document_service.get_document(doc_id, user_id=user_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: str, user_id: str = Query(...)):
    res = document_service.delete_document(doc_id, user_id=user_id)
    if not res.get("deleted"):
        raise HTTPException(status_code=404, detail=res.get("reason", "Document not found or unauthorized"))
    return res

@app.get("/api/rag/status")
def get_rag_status():
    return {
        "index": vector_store_service.get_index_info(),
        "embeddingProvider": embedding_service.get_active_provider_info()
    }

@app.post("/api/documents/upload")
async def upload_document(
    files: Optional[List[UploadFile]] = File(None),
    file: Optional[UploadFile] = File(None),
    title: Optional[str] = Form(None),
    user_id: str = Form("guest")
):
    upload_list = []
    if files:
        upload_list.extend(files)
    if file and file not in upload_list:
        upload_list.append(file)

    if not upload_list:
        raise HTTPException(status_code=400, detail="No files provided for upload")

    files_data = []
    for f in upload_list:
        contents = await f.read()
        filename = f.filename or "uploaded_file"
        files_data.append((contents, filename))

    res = await run_in_threadpool(document_service.process_multiple_files, files_data, user_id, title)
    return res

# --- Teaching & Lessons ---
@app.post("/api/lessons/generate")
def generate_lesson(req: LessonGenerateRequest):
    return ai_teaching_service.generate_lesson(
        topic=req.topic,
        subject=req.subject,
        academic_level=req.academic_level,
        language=req.language,
        explanation_mode=req.explanation_mode,
        document_id=req.document_id,
        user_id=req.user_id
    )

@app.post("/api/lessons/doubt")
def ask_doubt(req: DoubtRequest):
    return ai_teaching_service.answer_doubt(
        lesson_id=req.lesson_id,
        question=req.question,
        language=req.language,
        explanation_mode=req.explanation_mode,
        user_id=req.user_id
    )

# --- Exam Marks Content Estimator ---
@app.get("/api/lessons/exam-marks-guide")
def get_exam_marks_guide(
    topic: str = Query(...),
    marks: int = Query(5),
    subject: str = Query("General"),
    language: str = Query("en")
):
    return marks_guide_service.get_content_guide(topic, marks, subject, language)

# --- Visuals ---
@app.get("/api/visuals")
def list_visuals():
    return visual_service.list_all_visuals()

@app.get("/api/visuals/concept")
def get_visual_for_concept(topic: str = Query(...)):
    return visual_service.detect_visual_concept(topic)

# --- Assessments ---
@app.get("/api/assessments/quiz")
def get_quiz(
    topic: str = Query(...),
    subject: str = Query("General Academics"),
    language: str = Query("en"),
    document_id: Optional[str] = Query(None),
    user_id: str = Query("guest")
):
    return assessment_service.generate_quiz(topic, subject, language, document_id=document_id, user_id=user_id)

@app.post("/api/assessments/evaluate")
def evaluate_quiz(req: QuizEvaluateRequest):
    return assessment_service.evaluate_quiz(
        user_id=req.user_id,
        topic=req.topic,
        subject=req.subject,
        questions=req.questions,
        student_answers=req.student_answers,
        lesson_id=req.lesson_id,
        language=req.language
    )

# --- Teach Me Back ---
@app.post("/api/teach-back/evaluate")
def evaluate_teach_back(req: TeachBackRequest):
    return teach_back_service.evaluate_explanation(
        user_id=req.user_id,
        topic=req.topic,
        subject=req.subject,
        student_explanation=req.student_explanation,
        input_language=req.input_language,
        document_id=req.document_id
    )

# --- Language Bridge ---
@app.get("/api/language-bridge")
def get_language_bridge(
    topic: str = Query(...),
    regional_language: str = Query("kn"),
    document_id: Optional[str] = Query(None),
    user_id: str = Query("guest")
):
    return language_bridge_service.get_bridge_data(topic, regional_language, document_id=document_id, user_id=user_id)

# --- Learning Analytics & Progress ---
@app.get("/api/analytics")
def get_analytics(user_id: str = "guest"):
    return learning_analytics_service.get_dashboard_summary(user_id)

# --- Revision Coach ---
@app.get("/api/revision")
def get_revision(user_id: str = "guest"):
    return revision_service.get_revision_recommendations(user_id)

# --- Knowledge Map ---
@app.get("/api/knowledge-map")
def get_knowledge_map(subject: str = Query("Physics")):
    return knowledge_map_service.get_map(subject)

# --- Speech Config ---
@app.get("/api/speech/config")
def get_speech_config(language: str = Query("kn")):
    return speech_service.get_speech_config(language)

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from pathlib import Path

@app.post("/api/speech/tts")
async def synthesize_tts(req: TTSRequest):
    try:
        audio_bytes = await speech_service.synthesize_speech(
            text=req.text,
            language=req.language,
            speed=req.speed,
            voice_gender=req.voice_gender
        )
        return Response(content=audio_bytes, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Neural TTS unavailable: {str(e)}")

# --- Settings & Dynamic API Key ---
@app.post("/api/settings/gemini-key")
def update_gemini_key(req: ApiKeyRequest):
    ai_teaching_service.set_api_key(req.api_key)
    teach_back_service.set_api_key(req.api_key)
    document_service.set_api_key(req.api_key)
    embedding_service.set_api_key(req.api_key)
    return {"status": "success", "geminiActive": ai_teaching_service.is_gemini_active()}

# --- Download Pitch Deck PDF ---
@app.get("/download-pitch-deck")
@app.get("/api/pitch-deck/download")
def download_pitch_deck():
    pdf_path = Path(__file__).resolve().parent.parent / "Learnmate_AI_Pitch_Deck.pdf"
    if pdf_path.exists():
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename="Learnmate_AI_Pitch_Deck.pdf",
            headers={"Content-Disposition": "attachment; filename=Learnmate_AI_Pitch_Deck.pdf"}
        )
    raise HTTPException(status_code=404, detail="Pitch deck not found")

# Static files mounting (serves compiled React frontend)
FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = FRONTEND_DIST / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(FRONTEND_DIST / "index.html")

