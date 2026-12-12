import sqlite3
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from backend.config import DATA_DIR

DB_PATH = DATA_DIR / "learnmate.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Student Profile
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_profiles (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        mobile_hash TEXT UNIQUE,
        mobile_masked TEXT,
        academic_level TEXT NOT NULL, -- school, pu, degree
        stream TEXT NOT NULL,         -- Science, MPC, CSE, etc.
        subjects TEXT,                -- JSON list
        preferred_language TEXT NOT NULL DEFAULT 'en', -- kn, en, hi, te
        voice_speed REAL DEFAULT 1.0,
        explanation_style TEXT DEFAULT 'simple',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    """)

    # Safe migration for existing databases lacking mobile_hash / mobile_masked
    cursor.execute("PRAGMA table_info(student_profiles)")
    existing_cols = {row[1] for row in cursor.fetchall()}
    if "mobile_hash" not in existing_cols:
        cursor.execute("ALTER TABLE student_profiles ADD COLUMN mobile_hash TEXT")
        cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_student_mobile_hash ON student_profiles(mobile_hash)")
    if "mobile_masked" not in existing_cols:
        cursor.execute("ALTER TABLE student_profiles ADD COLUMN mobile_masked TEXT")

    # Uploaded Materials / Documents
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        title TEXT NOT NULL,
        filename TEXT NOT NULL,
        filepath TEXT NOT NULL,
        filetype TEXT NOT NULL,
        extracted_text TEXT,
        chapters_json TEXT, -- List of {chapter, page_range, topics}
        word_count INTEGER DEFAULT 0,
        indexing_status TEXT DEFAULT 'ready',
        chunk_count INTEGER DEFAULT 0,
        created_at TEXT NOT NULL
    );
    """)

    cursor.execute("PRAGMA table_info(documents)")
    doc_cols = {row[1] for row in cursor.fetchall()}
    if "indexing_status" not in doc_cols:
        cursor.execute("ALTER TABLE documents ADD COLUMN indexing_status TEXT DEFAULT 'ready'")
    if "chunk_count" not in doc_cols:
        cursor.execute("ALTER TABLE documents ADD COLUMN chunk_count INTEGER DEFAULT 0")

    # RAG Document Chunks Metadata
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS document_chunks (
        id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        chunk_index INTEGER NOT NULL,
        faiss_id INTEGER NOT NULL UNIQUE,
        page_number INTEGER DEFAULT 1,
        section_heading TEXT,
        content TEXT NOT NULL,
        content_hash TEXT NOT NULL,
        token_count INTEGER DEFAULT 0,
        extraction_method TEXT,
        embedding_provider TEXT,
        embedding_model TEXT,
        vector_dim INTEGER,
        created_at TEXT NOT NULL
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_chunks_doc_user ON document_chunks(document_id, user_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_chunks_faiss ON document_chunks(faiss_id)")

    # Persistent FAISS Index Metadata
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rag_index_meta (
        id TEXT PRIMARY KEY,
        embedding_provider TEXT NOT NULL,
        embedding_model TEXT NOT NULL,
        model_version TEXT NOT NULL,
        vector_dim INTEGER NOT NULL,
        next_faiss_id INTEGER NOT NULL DEFAULT 1,
        updated_at TEXT NOT NULL
    );
    """)

    # Lessons
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lessons (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        document_id TEXT,
        topic TEXT NOT NULL,
        subject TEXT NOT NULL,
        academic_level TEXT NOT NULL,
        language TEXT NOT NULL,
        explanation_mode TEXT NOT NULL,
        summary TEXT,
        content TEXT NOT NULL,
        visual_concept TEXT,
        created_at TEXT NOT NULL
    );
    """)

    # Conversations / Doubts & Follow-ups
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS conversations (
        id TEXT PRIMARY KEY,
        lesson_id TEXT,
        user_id TEXT NOT NULL,
        role TEXT NOT NULL, -- student, assistant
        text TEXT NOT NULL,
        language TEXT NOT NULL,
        explanation_mode TEXT,
        visual_concept TEXT,
        created_at TEXT NOT NULL
    );
    """)

    # Assessments & Quizzes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS assessments (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        lesson_id TEXT,
        topic TEXT NOT NULL,
        subject TEXT NOT NULL,
        score INTEGER NOT NULL,
        total_questions INTEGER NOT NULL,
        questions_json TEXT NOT NULL,
        answers_json TEXT NOT NULL,
        misconceptions_json TEXT,
        feedback TEXT,
        created_at TEXT NOT NULL
    );
    """)

    # Concept Mastery
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS concept_mastery (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        subject TEXT NOT NULL,
        topic TEXT NOT NULL,
        mastery_score REAL DEFAULT 0.0, -- 0 to 100
        total_attempts INTEGER DEFAULT 0,
        status TEXT DEFAULT 'practicing', -- needs_revision, practicing, mastered
        last_assessed TEXT NOT NULL,
        UNIQUE(user_id, topic)
    );
    """)

    # Misconceptions Tracker
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS misconceptions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        topic TEXT NOT NULL,
        misconception_text TEXT NOT NULL,
        correction_text TEXT NOT NULL,
        occurred_count INTEGER DEFAULT 1,
        resolved INTEGER DEFAULT 0,
        last_seen TEXT NOT NULL
    );
    """)

    # Teach Me Back Submissions
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS teach_back_sessions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        topic TEXT NOT NULL,
        subject TEXT NOT NULL,
        student_explanation TEXT NOT NULL,
        input_language TEXT NOT NULL,
        conceptual_score INTEGER NOT NULL, -- 0 to 100
        fluency_score INTEGER NOT NULL,    -- 0 to 100 evaluated separately!
        feedback TEXT NOT NULL,
        key_points_covered TEXT,           -- JSON array
        missing_points TEXT,               -- JSON array
        created_at TEXT NOT NULL
    );
    """)

    # Revision Schedules (Spaced Repetition)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS revision_schedules (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        topic TEXT NOT NULL,
        subject TEXT NOT NULL,
        next_review_date TEXT NOT NULL,
        repetition_count INTEGER DEFAULT 0,
        interval_days INTEGER DEFAULT 1,
        ease_factor REAL DEFAULT 2.5,
        status TEXT DEFAULT 'pending', -- pending, completed
        created_at TEXT NOT NULL,
        UNIQUE(user_id, topic)
    );
    """)

    conn.commit()
    conn.close()

init_db()
