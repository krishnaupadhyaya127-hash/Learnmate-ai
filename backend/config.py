import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent
DATA_DIR = BACKEND_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_DIR = BACKEND_DIR / "sample_materials"
FAISS_DIR = DATA_DIR / "faiss_index"

DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
FAISS_DIR.mkdir(parents=True, exist_ok=True)

# API Keys & LLM Config
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")

# RAG & Embedding Config
GEMINI_EMBEDDING_MODEL = os.environ.get("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
LOCAL_EMBEDDING_MODEL = os.environ.get("LOCAL_EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
RAG_CHUNK_SIZE = int(os.environ.get("RAG_CHUNK_SIZE", "220"))
RAG_CHUNK_OVERLAP = int(os.environ.get("RAG_CHUNK_OVERLAP", "40"))
RAG_RELEVANCE_THRESHOLD = float(os.environ.get("RAG_RELEVANCE_THRESHOLD", "0.18"))

# Supported Languages & Tracks
SUPPORTED_LANGUAGES = {
    "kn": {"name": "Kannada", "native": "ಕನ್ನಡ", "locale": "kn-IN"},
    "en": {"name": "English", "native": "English", "locale": "en-IN"},
    "hi": {"name": "Hindi", "native": "हिन्दी", "locale": "hi-IN"},
    "te": {"name": "Telugu", "native": "తెలుగు", "locale": "te-IN"},
}

SUPPORTED_TRACKS = {
    "school": {
        "name": "School (Class 8-10)",
        "subjects": ["Mathematics", "Science"]
    },
    "pu": {
        "name": "Pre-University (PUC / Class 11-12)",
        "subjects": ["Physics", "Chemistry", "Mathematics"]
    },
    "degree": {
        "name": "Undergraduate / Degree (Engineering)",
        "subjects": ["Computer Science", "Engineering Mathematics"]
    }
}

EXPLANATION_MODES = [
    {"id": "simple", "name": "Simple Explanation", "desc": "Beginner-friendly language, intuition first"},
    {"id": "detailed", "name": "Detailed Explanation", "desc": "Step-by-step in-depth concept breakdown"},
    {"id": "realworld", "name": "Real-World Examples", "desc": "Connects theory to everyday situations & analogies"},
    {"id": "technical", "name": "Technical & Definitions", "desc": "Formal terminology, standard scientific definitions"},
    {"id": "exam", "name": "Exam Preparation", "desc": "High-scoring answer formats, key marks-fetching points"},
    {"id": "mathematical", "name": "Mathematical & Derivations", "desc": "Equations, formulas, step-by-step proofs & numericals"}
]
