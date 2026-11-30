# LEARNMATE AI 🌟
## Multilingual, Voice-First, Visual AI Personal Learning Platform

> **Tagline:** **LEARN WITHOUT FEAR.**  
> **Supporting Tagline:** *"Your language. Your pace. Your understanding."*

LEARNMATE AI is a personalized AI learning companion designed for students across India (School, Pre-University, and Engineering/Degree learners). It creates a comfortable, encouraging environment where students can ask unlimited questions, repeat doubts without embarrassment, learn in their mother tongue, explore interactive visual simulations, and master academic concepts.

---

## ⚡ Quick Start: Single-Command Docker Run (Hackathon Evaluator)

The platform is 100% self-contained and starts with **one command** without needing any API keys, setup steps, or `.env` configuration:

```bash
docker compose up --build
```
*(or `docker-compose up --build`)*

Once started, open your browser at:
- **`http://localhost:8000`** (or **`http://localhost:3000`**)

Both ports `8000` and `3000` are bound and immediately display the full interactive application!

---

## 🚀 Core Product Capabilities & Innovations

### 1. Document Intelligence Engine (Multiple Photos & PDF Upload)
- **Multi-File Upload:** Accepts multiple photos of handwritten notes or textbook pages at once (handling multi-page notes, camera captures, or PDFs).
- **Intelligent Academic Concept Extraction:** Automatically identifies core curriculum subjects:
  - *Engineering:* Software Engineering & Project Management (SEPM / Types of Engineering Research), Theory of Computation (DFA Minimization), Sorting Algorithms & Binary Trees.
  - *Pre-University:* Physics (Newton's Laws of Motion, Linear Momentum), Mathematics (Differential Calculus & Limits), Electronics (Ohm's Law & Circuit Analysis).
  - *School / General:* Biology (Photosynthesis & Energy), Chemistry (Atomic & Chemical Bonds).
- **Pure Academic Grounding (Zero Metadata Leakage):** Completely strips file names, resolutions, and scan artifacts (`1600x1180 px`, `WhatsApp Image...`) so students only see authentic educational content.
- **Pre-Seeded Curriculums:** Includes pre-loaded curriculum tracks for immediate exploration.

### 2. Teaching Intelligence Engine (6 Distinct Explanation Modes)
Students can switch between 6 genuinely distinct pedagogical modes at any moment:
1. **🌱 Simple Intuition:** Beginner-friendly words, intuitive analogies, and pure mental models without intimidating technical jargon.
2. **🔍 Detailed Masterclass:** Comprehensive step-by-step teaching exploring foundational principles and deep theoretical relationships.
3. **🌍 Real-World Applications:** Concrete industry and daily-life engineering scenarios (e.g. AWS/Kubernetes container telemetry, Tesla autonomous vehicle edge latency, Spotify A/B testing, BMTC buses, and cricket catches).
4. **📐 Technical Specifications:** Rigorous formal academic definitions, hypothesis testing frameworks ($H_0$ vs $H_a$), empirical validity criteria (Internal, External, Construct, Conclusion), and SI units.
5. **📝 Exam Preparation:** University/Board model answer structures broken down by mark allocations (2-mark definitions, 6-mark comparative matrices, scoring tips, and pitfalls to avoid).
6. **∑ Mathematical Derivations:** Step-by-step derivations, statistical formulations (Student's $t$-statistic, sample size formulas), calculus differentiation, and algorithmic complexity proofs.

### 3. Visual Intelligence Engine (Split-Screen Interactive Learning)
The Star Split-Screen Workspace pairs written explanations with real-time interactive HTML5 Canvas 2D simulations:
- **Types of Engineering Research (SEPM):** Interactive 3-pillar comparative matrix (Descriptive vs Analytical, Applied vs Fundamental, Quantitative vs Qualitative).
- **Automata DFA Minimization:** Interactive state transition table and equivalence class collapsing ($[A, G], [B, F], [C, E]$).
- **Newton's Second Law ($F = ma$):** Physics dynamics cart with mass and force interactive sliders showing real-time velocity and acceleration vectors.
- **Newton's Third Law ($F_{AB} = -F_{BA}$):** Action-reaction collision pairs with customizable momentum transfers.
- **Calculus Derivatives:** Interactive secant slope secant-to-tangent limit transition as $\Delta x \to 0$.
- **Sorting Algorithms:** Step-by-step array visualizer comparing Bubble Sort vs Merge Sort with color-coded element swaps.
- **Electric Circuits:** Interactive Ohmic resistor circuit adjusting potential difference ($V$) and current ($I$).
- **Curated Educational Video References:** Verified links to Khan Academy, 3Blue1Brown, and MIT OpenCourseWare.

### 4. Multilingual & Voice-First Interaction
- **Full Regional Language Support:** Complete teaching, doubt-resolution, and voice interaction in **Kannada (`kn-IN`)**, **English (`en-IN`)**, **Hindi (`hi-IN`)**, and **Telugu (`te-IN`)**.
- **Voice Answering & Doubt Resolution:** Ask questions naturally using voice or text; the supportive AI responds encouragingly with zero judgment.
- **Unified Bilingual Audio Lesson:** Listen to the entire bilingual lesson read aloud in regional language and academic English with a single click.

### 5. Exam Marks Content Predictor (Target Marks Guide)
- Enter or select target marks: **2 Marks**, **5 Marks**, or **10 Marks**.
- Predicts the exact **required word count**, **estimated page length**, and **time limit**.
- Outlines the **Examiner's Marking Rubric** (where marks are allocated for definitions, diagrams, derivations, and examples).
- Provides a high-scoring bulleted model outline to secure full marks.

### 6. "Teach Me Back" Studio (Independent Dual-Score Rubric)
- The student speaks or types an explanation of the concept in their own words.
- **Dual-Score Rubric (Critical Innovation):**
  - **Conceptual Score (0-100):** Scientific depth, core principles, cause-and-effect relationships.
  - **English Fluency Score (0-100):** Scored *completely independently* so regional-medium students are never penalized in subject knowledge for imperfect English!
- Constructive feedback and actionable tips for academic English expression.

### 7. Language Bridge (Regional Language to Academic English)
- Understand the concept deeply in your mother tongue $\to$ comfortably transition into formal academic English.
- Interactive bilingual technical glossary cards (e.g. ಜಡತ್ವ $\to$ Inertia, ಸಂವೇಗ $\to$ Momentum, ವೇಗೋತ್ಕರ್ಷ $\to$ Acceleration).
- Formal sentence building blocks and examination answer patterns.

### 8. Voice-First Adaptive Assessments
- Spoken question delivery: Questions and options are read aloud in the student's chosen language.
- **Voice Answering:** Students can speak their answer (e.g. "Option A", "The first choice", or key terms) to select and submit.
- Misconception remediation: Diagnoses specific mistakes and offers supportive hints.

### 9. Learning Intelligence & Knowledge Map
- Concept mastery tracking across School, PU, and Engineering tracks.
- Spaced repetition revision coach (1 day, 3 days, 7 days schedules).
- Interactive visual Knowledge Map with prerequisite trees.

---

## 🏗️ Architecture & Technology Stack

```
learnmate-ai/
├── backend/
│   ├── config.py                 # Language profiles, academic tracks, explanation modes
│   ├── database.py               # SQLite schema (Profiles, Documents, Lessons, Quizzes, Mastery)
│   ├── main.py                   # FastAPI REST API & static bundle server
│   ├── test_api.py               # 15-point end-to-end integration test suite
│   ├── sample_materials/         # Pre-seeded curriculum notes (Physics, Math, CS)
│   └── services/
│       ├── document_service.py          # Multi-file photo/PDF OCR, clean concept indexing
│       ├── ai_teaching_service.py       # 6-mode teaching engine, Gemini API + Pedagogical engine
│       ├── visual_service.py            # Canvas simulation models & concept detectors
│       ├── speech_service.py            # Multilingual STT & TTS speech abstraction
│       ├── assessment_service.py        # Voice-first adaptive quiz & misconception detector
│       ├── teach_back_service.py        # Teach Me Back dual-score evaluator
│       ├── language_bridge_service.py   # Bilingual glossary & exam templates
│       ├── learning_analytics_service.py# Concept mastery & dashboard analytics
│       ├── revision_service.py          # Spaced repetition revision coach
│       └── knowledge_map_service.py     # Prerequisite graph & curriculum trees
├── frontend/
│   ├── index.html                # App shell with fonts & KaTeX math rendering
│   ├── package.json              # React 18, Vite, Lucide Icons, Tailwind CSS
│   ├── src/
│   │   ├── api.ts                # Typed client for backend REST APIs
│   │   ├── types.ts              # TypeScript domain definitions
│   │   ├── App.tsx               # Main application container & view router
│   │   ├── components/
│   │   │   ├── layout/Navbar.tsx
│   │   │   ├── modals/OnboardingModal.tsx
│   │   │   ├── visuals/VisualSimulation.tsx    # Interactive Canvas simulations (SEPM, DFA, F=ma, Sort)
│   │   │   ├── voice/VoiceInteractionBar.tsx   # Mic speech-to-text & TTS controls
│   │   │   └── views/
│   │   │       ├── LandingPage.tsx             # "Learn Without Fear" presentation & track picker
│   │   │       ├── DashboardView.tsx           # Welcome, quick search, revision coach
│   │   │       ├── WorkspaceView.tsx           # Split-screen workspace with visualizer & marks guide
│   │   │       ├── LibraryView.tsx             # Multi-photo/PDF upload & material browser
│   │   │       ├── AssessmentView.tsx          # Spoken voice adaptive quiz
│   │   │       ├── TeachMeBackView.tsx         # Dual-score "Teach Me Back" studio
│   │   │       ├── LanguageBridgeView.tsx      # Bilingual vocabulary & sentence bridge
│   │   │       ├── AnalyticsView.tsx           # Multi-dimensional mastery & Knowledge Map
│   │   │       └── SettingsView.tsx            # Preferences, voice speed & optional API key
│   └── dist/                     # Compiled production assets
├── Dockerfile                    # Multi-stage production container build
├── docker-compose.yml            # Single-command startup with dual-port mapping
├── requirements.txt              # FastAPI, Uvicorn, pypdf, Pillow, httpx
├── .env.example                  # Environment configuration with placeholders
└── start.sh                      # Local startup script
```

---

## ⚙️ Running the Platform

### Option 1: Docker Compose (Single Command — Recommended)
```bash
docker compose up --build
```
Open **`http://localhost:8000`** or **`http://localhost:3000`** in your browser.

### Option 2: Local Startup Script
```bash
./start.sh
```
Open **`http://localhost:8000`** in your browser.

### Option 3: Manual Execution
```bash
# 1. Install dependencies
pip install -r requirements.txt
cd frontend && npm install && npm run build && cd ..

# 2. Start server
PYTHONPATH=. python3 -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

# 3. Run test suite
PYTHONPATH=. python3 backend/test_api.py
```

---

## 🔑 Zero-Secret Startup Guarantee
- **Evaluator Ready:** The application starts and displays its main screen immediately **without requiring any secret API keys** (like OpenAI or Google keys).
- **Built-in Pedagogical Intelligence Engine:** Operates 100% offline and securely, providing authentic lessons, interactive visual simulations, adaptive quizzes, and evaluations across all 4 languages.
- **Optional Gemini Integration:** Users who wish to connect live cloud LLMs can configure `GEMINI_API_KEY` in `.env` or directly through the in-app **Settings $\to$ AI Provider** interface.

---

## 🏆 Hackathon Build Compliance Verification

| Hackathon Requirement | Status | How It Is Satisfied |
|---|---|---|
| **Code on Public GitHub** | ✅ Pass | Repository ready on `main` branch with clean git commit history. |
| **`docker-compose.yml` Startup** | ✅ Pass | Starts the full multi-tier application with `docker compose up --build`. |
| **Port Mapping in Docker** | ✅ Pass | Maps `8000:8000` and `3000:8000`, immediately serving the live UI. |
| **Zero-Secret Key Startup** | ✅ Pass | Starts without any required API keys; features built-in pedagogical engine. |
| **`.env.example` Provided** | ✅ Pass | Provided with placeholder values; starts smoothly without `.env`. |
| **>300 Lines of Original Code** | ✅ Pass | Over **8,900 lines** of original, custom-crafted frontend and backend code. |

---

## 🌐 One-Click Cloud Deployment Options

### Deploying to Render
1. Create a free account at [render.com](https://render.com).
2. Click **New +** $\to$ **Web Service** $\to$ Connect your public GitHub repository.
3. Select **Docker** as the Runtime and leave environment variables empty.
4. Click **Deploy Web Service**. Render builds the multi-stage Docker container and provides an instant `https://<app>.onrender.com` URL.

### Deploying to Railway
1. Go to [railway.app](https://railway.app).
2. Click **New Project** $\to$ **Deploy from GitHub repo**.
3. Railway auto-detects `docker-compose.yml` and `Dockerfile` and deploys on a live public URL.
