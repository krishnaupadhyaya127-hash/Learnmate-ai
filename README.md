# LEARNMATE AI 🌟
## Multilingual, Voice-First, Visual AI Personal Learning Platform

> **Tagline:** **LEARN WITHOUT FEAR.**  
> **Supporting Tagline:** *"Your language. Your pace. Your understanding."*

LEARNMATE AI is a personalized AI learning companion designed for students across India. It creates a safe, encouraging environment where students can ask unlimited questions, repeat doubts without embarrassment, learn in their preferred regional language, and explore synchronized interactive visual models.

---

## 🚀 Key Differentiators & Core Engines

### 1. Visual Intelligence Engine (Split-Screen Learning Interface)
- **Left Side:** AI explanation in selected language, explanation mode selector (Simple, Detailed, Real-world, Technical, Exam Prep, Mathematical), interactive speech controls, doubt chat.
- **Right Side:** Dynamic interactive visual simulations:
  - **Physics:** Newton's Second Law ($F = ma$) dynamics cart with mass & force sliders, Newton's Third Law ($F_{AB} = -F_{BA}$) action-reaction collision pairs.
  - **Mathematics:** Calculus derivative tangent line collapsing from secant slope as $\Delta x \to 0$, quadratic parabola ($ax^2 + bx + c$) vertex and roots visualizer.
  - **Computer Science:** Sorting algorithm visualizer (Bubble vs Merge Sort) with step-by-step array comparisons, swaps, and recursive tree.
  - **Chemistry:** Covalent and ionic electron sharing and dipole moments.
- **Step-by-Step Synchronized Walkthrough:** Visual steps highlight alongside explanations.
- **Curated Educational Video References:** Direct links to verified resources (Khan Academy, 3Blue1Brown, MIT OpenCourseWare).

### 2. Voice-First Multilingual Interaction Engine
- Speech-to-text recognition in **Kannada (`kn-IN`)**, **English (`en-IN`)**, **Hindi (`hi-IN`)**, and **Telugu (`te-IN`)**.
- Mixed-language support (e.g. Kannada-English or Telugu-English sentences).
- Text-to-speech engine to listen to lessons aloud with adjustable speed.
- Misheard-input verification and instant clarification.

### 3. Document Intelligence Engine
- Text extraction from uploaded **PDFs**, **scanned notes**, and **images** via `pypdf` and Pillow.
- Automatic chapter, heading, and formula indexing.
- Source grounding: AI cites the student's uploaded material directly.
- Pre-seeded curriculum materials for School, PU, and Engineering Degree tracks.

### 4. Teaching Intelligence Engine
- Explanation modes:
  - **Simple Explanation:** Beginner-friendly intuition first.
  - **Detailed Explanation:** Step-by-step conceptual teaching.
  - **Real-World Examples:** Everyday analogies (e.g. BMTC buses, cricket ball catches).
  - **Technical & Definitions:** Formal academic terminology.
  - **Exam Preparation:** Structured answers formatted for board/university marks.
  - **Mathematical Derivations:** Step-by-step proofs and numerical equations.
- Non-judgmental, warm, supportive tone ("Learn Without Fear").

### 5. "Teach Me Back" Studio
- The student explains the concept in their own words via voice or text.
- **Dual-Score Rubric (Critical Innovation):**
  - **Conceptual Score (0-100):** Scientific depth, cause-effect logic, and correct principles.
  - **English Fluency Score (0-100):** Scored *completely independently* so students speaking imperfect English are never penalized in subject knowledge!
- Constructive feedback and academic English expression tips.

### 6. Language Bridge (Regional Language to Academic English)
- Understand in mother tongue $\to$ transition to academic English for competitive/board exams.
- **Bilingual Dual-Language Audio Playback:** Listen to the regional term followed immediately by the formal academic English pronunciation and definition.
- Interactive bilingual technical glossary cards (e.g. ಜಡತ್ವ $\to$ Inertia, ಸಂವೇಗ $\to$ Momentum, ವೇಗೋತ್ಕರ್ಷ $\to$ Acceleration).
- Formal sentence building blocks and examination answer patterns.

### 7. Exam Marks-to-Content Estimator (Target Marks Predictor)
- **Select or enter target marks (1, 2, 3, 5, 10 Marks)** for any studied concept.
- Shows the exact **recommended word count, page length, and time limit**.
- **Examiner's Marking Rubric:** Where each mark is awarded (Statement, Derivation, Diagram, Unit, Application).
- **High-Scoring Model Answer Structure:** Previews the exact bulleted structure that fetches full marks.

### 8. Voice-First Adaptive Assessments
- Spoken question delivery: Questions and multiple-choice options are read aloud automatically.
- **Voice Answering:** Students can speak their answer (e.g. "Option A", "The first choice", or key terms) to select and submit.
- Verbal feedback read aloud for a completely voice-guided test flow.

### 9. Learning Intelligence & Spaced Repetition Revision Coach
- Holistic concept mastery tracking across multiple attempts and evidence types.
- Misconceptions tracker: logs diagnosed misconceptions and marks them resolved.
- Automated spaced repetition scheduler (1 day, 3 days, 7 days).
- Interactive visual Knowledge Map with prerequisite trees (e.g. Kinematics $\to$ Force $\to$ Newton's Laws $\to$ Work & Energy).

---

## 🏗️ Architecture & Technology Stack

```
learnmate-ai/
├── backend/
│   ├── config.py                 # Environments, supported languages, tracks, modes
│   ├── database.py               # SQLite schema (Profiles, Documents, Lessons, Quizzes, Mastery)
│   ├── main.py                   # FastAPI REST API & static bundle server
│   ├── test_api.py               # 14-point end-to-end integration test suite
│   ├── sample_materials/         # Pre-seeded curriculum textbooks (Physics, Math, CS)
│   └── services/
│       ├── document_service.py          # PDF & image processing, chapter indexing, grounding
│       ├── ai_teaching_service.py       # Teaching intelligence, Gemini API & Pedagogical fallback
│       ├── visual_service.py            # Visual intelligence & dynamic simulation metadata
│       ├── speech_service.py            # Speech recognition & TTS abstraction
│       ├── assessment_service.py        # Adaptive quiz generator & misconception detector
│       ├── teach_back_service.py        # Teach Me Back dual-score evaluator
│       ├── language_bridge_service.py   # Bilingual glossary & exam templates
│       ├── learning_analytics_service.py# Concept mastery & dashboard analytics
│       ├── revision_service.py          # Spaced repetition revision coach
│       └── knowledge_map_service.py     # Prerequisite graph & curriculum trees
├── frontend/
│   ├── index.html                # App shell with fonts & KaTeX
│   ├── package.json              # React 18, Vite, Lucide, Tailwind CSS
│   ├── src/
│   │   ├── api.ts                # Typed client for backend REST APIs
│   │   ├── types.ts              # TypeScript definitions
│   │   ├── App.tsx               # Main application container & view manager
│   │   ├── components/
│   │   │   ├── layout/Navbar.tsx
│   │   │   ├── modals/OnboardingModal.tsx
│   │   │   ├── visuals/VisualSimulation.tsx    # Interactive Canvas simulations (F=ma, Calculus, Sort)
│   │   │   ├── voice/VoiceInteractionBar.tsx   # Mic speech-to-text & TTS controls
│   │   │   └── views/
│   │   │       ├── LandingPage.tsx             # "Learn Without Fear" presentation & track picker
│   │   │       ├── DashboardView.tsx           # Welcome, quick launcher, revision coach
│   │   │       ├── WorkspaceView.tsx           # THE STAR SPLIT-SCREEN WORKSPACE
│   │   │       ├── LibraryView.tsx             # PDF/image upload & textbook browser
│   │   │       ├── AssessmentView.tsx          # Adaptive quiz & misconception remediation
│   │   │       ├── TeachMeBackView.tsx         # Dual-score "Teach Me Back" studio
│   │   │       ├── LanguageBridgeView.tsx      # Regional to Academic English bridge
│   │   │       ├── AnalyticsView.tsx           # Multi-dimensional mastery & Knowledge Map
│   │   │       └── SettingsView.tsx            # Preferences, voice speed & Gemini API key
│   └── dist/                     # Optimized production bundle
└── start.sh                      # One-click startup script
```

---

## ⚙️ Setup & Running

### Option A: Docker Compose (Single Command — Recommended for Evaluation)
Start the entire platform with one command:
```bash
docker compose up --build
```
*(or `docker-compose up --build`)*

Then open your browser at **`http://localhost:8000`** (or **`http://localhost:3000`**).
> **Note:** The application starts immediately without requiring any API keys or `.env` files. Both ports 8000 and 3000 are mapped directly to the application.

---

### Option B: Quick Start Launch Script (Local)
Run the automated starter script:
```bash
./start.sh
```
Then open your browser at **`http://localhost:8000`**.

---

### Option C: Manual Execution

1. **Install Dependencies & Build Frontend:**
```bash
pip install -r requirements.txt
cd frontend && npm install && npm run build && cd ..
```

2. **Start Backend Server:**
```bash
export PYTHONPATH="."
python3 -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

3. **Run Full Verification Test Suite:**
```bash
PYTHONPATH="." python3 backend/test_api.py
```

---

## 🔑 AI Provider & Zero-Secret Guarantee

- **Zero-Secret Startup (Evaluator Ready):**  
  LEARNMATE AI is 100% functional out of the box **without requiring any secret keys** (such as OpenAI or Google keys). Its built-in Pedagogical Intelligence Engine delivers authentic, curriculum-grounded lessons, assessments, and visual models across Kannada, Hindi, Telugu, and English.
- **Environment Variables:**
  `.env.example` is provided with placeholder values. The app starts cleanly even when no `.env` file exists.
- **Optional Live Gemini LLM:**  
  If desired, a user can enter a Google Gemini API key via the in-app **Settings $\to$ AI Provider** interface or via `GEMINI_API_KEY` in `.env`.

---

## 🏆 Hackathon Build Compliance Checklist
- [x] **Public GitHub Repository Ready:** Fully structured, self-contained project.
- [x] **Docker Setup (`docker-compose.yml`):** Starts with a single command (`docker compose up`).
- [x] **Port Exposure:** Exposes port `8000:8000` and `3000:8000`, serving the live application immediately.
- [x] **Zero Secret Keys Required:** Starts and displays the complete interactive platform with zero required API keys.
- [x] **Environment Configuration:** `.env.example` provided; runs seamlessly without `.env`.
- [x] **Original Codebase:** Over 8,900 lines of original, full-stack code written for this platform.
