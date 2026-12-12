import json
import re
import uuid
import httpx
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple
from backend.config import GEMINI_API_KEY, GEMINI_MODEL, SUPPORTED_LANGUAGES
from backend.database import get_connection
from backend.services.document_service import document_service
from backend.services.visual_service import visual_service
from backend.services.translation_service import translation_service
from backend.services.rag_service import rag_service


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
        subject: str = "General Academics",
        academic_level: str = "pu",
        language: str = "en",
        explanation_mode: str = "simple",
        document_id: Optional[str] = None,
        user_id: str = "guest"
    ) -> Dict[str, Any]:
        """
        Generates a genuinely adaptive, mode-differentiated, source-grounded lesson
        in the student's selected language (kn, te, hi, en) with synchronized visuals.
        """
        lang_info = SUPPORTED_LANGUAGES.get(language, SUPPORTED_LANGUAGES["en"])

        grounding_text = ""
        grounding_source = None
        rag_citations: List[Dict[str, Any]] = []
        if document_id:
            doc_meta = document_service.get_document(document_id, user_id=user_id)
            if not doc_meta:
                return self._error_lesson(
                    user_id=user_id,
                    document_id=document_id,
                    topic=topic,
                    subject=subject,
                    academic_level=academic_level,
                    language=language,
                    explanation_mode=explanation_mode,
                    title="Document Not Found or Unauthorized",
                    message="We could not access the requested document for your account. Please upload your own study material or select a document from your personal library."
                )
            grounding_source = doc_meta["title"]
            if not topic.strip() or any(k in topic.lower() for k in ["uploaded material", "overview", "visual analysis"]):
                if doc_meta.get("title"):
                    topic = doc_meta["title"]

            # Retrieve top semantically + keyword relevant chunks via Hybrid RAG
            rag_res = rag_service.retrieve(
                query=topic,
                user_id=user_id,
                document_id=document_id,
                language=language,
                top_k=6,
                include_system=True
            )
            rag_citations = rag_res.get("citations", [])
            full_doc_text = doc_meta.get("extractedText") or ""
            grounding_text = rag_res.get("contextText") or full_doc_text[:8000]

            if subject in ("Subject", "Uploaded Notes", "General", "General Academics", ""):
                _, inferred_subj = document_service._infer_topic_and_subject_from_text(grounding_text, requested_title=topic)
                subject = inferred_subj

            if not grounding_text or len(grounding_text.strip()) < 15:
                return self._error_lesson(
                    user_id=user_id,
                    document_id=document_id,
                    topic=topic,
                    subject=subject,
                    academic_level=academic_level,
                    language=language,
                    explanation_mode=explanation_mode,
                    title=f"{topic} — Unreadable Content",
                    message="We could not extract clear educational text from this upload. Please upload a sharper, well-lit photograph or a text-readable PDF."
                )
        elif not topic.strip():
            return self._error_lesson(
                user_id=user_id,
                document_id=None,
                topic="No Topic Selected",
                subject=subject,
                academic_level=academic_level,
                language=language,
                explanation_mode=explanation_mode,
                title="Please Upload Notes or Enter a Topic",
                message="Upload your textbook PDF/photos in Step 1 (Study Materials), or type any topic you want to learn."
            )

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
                provider_used = f"pedagogical_engine (Gemini fallback: {str(e)[:40]})"
                lesson_data = self._generate_pedagogical_lesson(
                    topic=topic,
                    subject=subject,
                    academic_level=academic_level,
                    language_code=language,
                    mode=explanation_mode,
                    grounding_text=grounding_text,
                    grounding_source=grounding_source
                )
        else:
            lesson_data = self._generate_pedagogical_lesson(
                topic=topic,
                subject=subject,
                academic_level=academic_level,
                language_code=language,
                mode=explanation_mode,
                grounding_text=grounding_text,
                grounding_source=grounding_source
            )

        # Translate visual labels & steps when language != 'en' so the whole experience is multilingual
        if language != "en" and visual:
            visual = self._localize_visual(visual, language)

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
        lesson_data["sources"] = rag_citations
        lesson_data["provider"] = provider_used
        lesson_data["createdAt"] = datetime.now(timezone.utc).isoformat()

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

    def _error_lesson(
        self, user_id: str, document_id: Optional[str], topic: str, subject: str,
        academic_level: str, language: str, explanation_mode: str, title: str, message: str
    ) -> Dict[str, Any]:
        return {
            "id": str(uuid.uuid4()),
            "userId": user_id,
            "documentId": document_id,
            "topic": topic,
            "subject": subject,
            "academicLevel": academic_level,
            "language": language,
            "explanationMode": explanation_mode,
            "title": title,
            "summary": message,
            "content": f"### ⚠️ {title}\n{message}",
            "encouragement": "No worries! Upload a clear photo or PDF of your notes and we will teach it step by step.",
            "checkQuestion": "",
            "followUpSuggestions": [],
            "visual": visual_service.detect_visual_concept(topic=topic, content="", subject=subject),
            "provider": "pedagogical_engine",
            "createdAt": datetime.now(timezone.utc).isoformat()
        }

    def _localize_visual(self, visual: Dict[str, Any], language: str) -> Dict[str, Any]:
        """Translates visual title, description, and explanation steps into the selected language in one batch."""
        localized = dict(visual)
        try:
            items_to_tr: List[str] = []
            has_title = bool(visual.get("title"))
            has_desc = bool(visual.get("description"))
            steps_in = visual.get("explanationSteps", [])
            vd_in = visual.get("visualData")
            has_center = bool(vd_in and vd_in.get("centerTopic"))

            if has_title:
                items_to_tr.append(visual["title"])
            if has_desc:
                items_to_tr.append(visual["description"])
            for st in steps_in:
                items_to_tr.append(st.get("text", ""))
            if has_center:
                items_to_tr.append(vd_in["centerTopic"])

            if items_to_tr:
                translated = translation_service.translate_batch(items_to_tr, language)
                idx = 0
                if has_title:
                    localized["title"] = translated[idx]; idx += 1
                if has_desc:
                    localized["description"] = translated[idx]; idx += 1
                steps_out = []
                for st in steps_in:
                    st_copy = dict(st)
                    st_copy["text"] = translated[idx] or st.get("text", "")
                    idx += 1
                    steps_out.append(st_copy)
                localized["explanationSteps"] = steps_out
                if has_center:
                    vd = dict(vd_in)
                    vd["centerTopic"] = translated[idx]
                    localized["visualData"] = vd
        except Exception as e:
            print(f"Visual localization warning: {e}")
        return localized

    def answer_doubt(
        self,
        lesson_id: str,
        question: str,
        language: str = "en",
        explanation_mode: str = "simple",
        user_id: str = "guest"
    ) -> Dict[str, Any]:
        """Supportive, fear-free doubt resolution grounded in the active student's lesson."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM lessons WHERE id = ? AND user_id = ?", (lesson_id, user_id))
        lesson = cursor.fetchone()
        conn.close()

        topic = lesson["topic"] if lesson else "Your Study Topic"
        lesson_doc_id = lesson["document_id"] if lesson and "document_id" in lesson.keys() else None
        lesson_content = lesson["content"] if lesson else ""
        provider_used = "gemini" if self.is_gemini_active() else "pedagogical_engine"

        # Hybrid RAG retrieval for the student's follow-up doubt (conversation-aware + cross-lingual)
        doubt_sources: List[Dict[str, Any]] = []
        rag_context = ""
        if lesson_doc_id:
            rag_res = rag_service.retrieve(
                query=question,
                user_id=user_id,
                document_id=lesson_doc_id,
                lesson_id=lesson_id,
                language=language,
                top_k=4,
                include_system=True
            )
            doubt_sources = rag_res.get("citations", [])
            rag_context = rag_res.get("contextText", "")
        else:
            # Try searching across all of this user's indexed documents if no specific doc_id on lesson
            rag_res = rag_service.retrieve(
                query=question,
                user_id=user_id,
                lesson_id=lesson_id,
                language=language,
                top_k=3,
                include_system=False
            )
            if rag_res.get("hasRelevantContent"):
                doubt_sources = rag_res.get("citations", [])
                rag_context = rag_res.get("contextText", "")

        effective_context = rag_context if rag_context else lesson_content

        if self.is_gemini_active():
            try:
                answer_text = self._gemini_answer_doubt(topic, question, effective_context, language, explanation_mode)
            except Exception:
                answer_text = self._grounded_answer_doubt(topic, question, language, explanation_mode, effective_context)
        else:
            answer_text = self._grounded_answer_doubt(topic, question, language, explanation_mode, effective_context)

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
            "sources": doubt_sources,
            "language": language,
            "provider": provider_used,
            "createdAt": created_at
        }

    def _get_mode_prompt_instruction(self, mode: str) -> str:
        instructions = {
            "simple": "SIMPLE MODE: Teach like a warm personal tutor to a first-time learner. Short sentences, explain technical terms before using them, everyday analogies, check understanding.",
            "detailed": "DETAILED MODE: Provide a comprehensive, structured explanation covering definition, background/purpose, all subtopics, step-by-step working, formulas, examples, advantages/limitations, and concluding summary. Do NOT artificially shorten.",
            "realworld": "REAL-WORLD MODE: Explain the concept first, then connect it to 3+ specific real-world/industry/everyday situations for THIS exact topic, how it operates in each, what happens if it didn't exist, and practical challenges.",
            "technical": "TECHNICAL MODE: Formal academic definitions, rigorous terminology, mathematical/logical foundations, internal architecture/mechanisms, equations, technical examples, and boundary limitations.",
            "exam": "EXAM PREPARATION MODE: Structured answers for 2-mark, 5-mark, and 10-mark questions directly from the uploaded material, including definitions, key points, diagram guidance, and conclusions.",
            "mathematical": "DERIVATIONS MODE: Step-by-step mathematical/scientific derivations, formula variable meanings, why each substitution is performed, and final highlighted result. If no derivation applies, state so clearly."
        }
        return instructions.get(mode, instructions["simple"])

    def _generate_with_gemini(
        self, topic: str, subject: str, academic_level: str,
        language: str, mode: str, grounding_text: str, grounding_source: Optional[str]
    ) -> Dict[str, Any]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        mode_instruction = self._get_mode_prompt_instruction(mode)

        system_instruction = f"""You are LEARNMATE AI, a personal, empathetic, world-class educator for Indian students.
Central motto: 'LEARN WITHOUT FEAR. Your language. Your pace. Your understanding.'
Rules:
1. Write the ENTIRE response (title, summary, all headings, explanations, examples, checkQuestion, followUpSuggestions) naturally in {language}. Retain key English technical terms in brackets where helpful.
2. Mode: {mode}. {mode_instruction}
3. Grounding: Base your teaching strictly on the provided Reference Material when present. Never talk about file formats (JPEG/PNG/PDF). Never use boilerplate headings like 'Extracted from Your Uploaded Notes'.
4. Adaptive Depth: Match explanation depth to the length and richness of the uploaded material and academic level ({academic_level}).
5. Return JSON with keys: title, summary, content (rich markdown), encouragement, checkQuestion, followUpSuggestions (3 items).
"""
        prompt = f"Topic: {topic}\nSubject: {subject}\nAcademic Level: {academic_level}\nMode: {mode}\nLanguage: {language}\nReference Material:\n{grounding_text}"

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": system_instruction}]},
            "generationConfig": {"temperature": 0.4, "responseMimeType": "application/json"}
        }
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)

    def _gemini_answer_doubt(self, topic: str, question: str, lesson_content: str, language: str, mode: str) -> str:
        lang_name = SUPPORTED_LANGUAGES.get(language, SUPPORTED_LANGUAGES["en"])["name"]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        prompt = (
            f"You are LEARNMATE AI. Answer the student's doubt warmly in {lang_name} ({language}).\n"
            f"Topic: {topic}\nMode: {mode}\nLesson Context:\n{lesson_content[:3000]}\n\n"
            f"Student's Doubt: {question}\n"
            "Explain clearly, never shame the student, and stay grounded in the lesson."
        )
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            return resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()

    def _parse_source_structure(self, text: str) -> Dict[str, Any]:
        """Extracts structured educational components (subtopics, definitions, formulas, steps, sentences) from source text."""
        lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
        cleaned_lines: List[str] = []
        subtopics: List[str] = []
        definitions: List[str] = []
        formulas: List[str] = []
        processes: List[str] = []

        for ln in lines:
            if re.search(r'(---+\s*Page|\bpx\b|\.jpeg|\.png|\.pdf)', ln, re.IGNORECASE):
                continue
            clean_l = re.sub(r'^(#+\s*)', '', ln).replace("**", "").strip()
            if len(clean_l) < 4:
                continue
            cleaned_lines.append(clean_l)

            if ln.startswith("#") or re.match(r'^(\d+\.\d+|\d+\.|[A-Z]\.)\s+[A-Z]', clean_l):
                if len(clean_l) <= 95:
                    subtopics.append(clean_l)

            if re.search(r'\b(is defined as|refers to|means|is a|are the|represents|known as)\b', clean_l, re.IGNORECASE):
                definitions.append(clean_l)

            if re.search(r'(=|->|→|\\lim|\\frac|d/dx|O\(|Δ|delta|\bH2O\b|\bCO2\b|\bATP\b)', clean_l):
                formulas.append(clean_l)

            if re.match(r'^(\d+[\.\)]|step\s*\d+|first|second|third|then|next|finally)', clean_l, re.IGNORECASE):
                processes.append(clean_l)

        # Sentence-level breakdown for adaptive depth
        raw_joined = " ".join(cleaned_lines)
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', raw_joined) if len(s.strip()) > 12]

        return {
            "lines": cleaned_lines,
            "subtopics": subtopics,
            "definitions": definitions,
            "formulas": formulas,
            "processes": processes,
            "sentences": sentences
        }

    def _get_realworld_examples_for_subject(self, topic: str, subject: str) -> List[Tuple[str, str]]:
        """Returns concrete, subject-grounded real-world applications without unrelated generic filler."""
        s_low = (subject + " " + topic).lower()
        if any(k in s_low for k in ["physics", "newton", "force", "motion", "momentum", "thermo", "ohm", "circuit", "wave"]):
            return [
                ("Vehicle Braking & Safety Airbags", f"Engineers apply {topic} to calculate stopping distances and lengthen impact duration so passenger forces stay within safe limits."),
                ("Power Grids & Consumer Electronics", f"Circuit designers and aerospace teams rely on {topic} to size components, control energy transfer, and prevent overload failures.")
            ]
        if any(k in s_low for k in ["chemistry", "bond", "covalent", "ionic", "acid", "molecule", "reaction"]):
            return [
                ("Pharmaceutical Drug Design & Water Purification", f"Understanding {topic} lets chemists predict molecular polarity, solubility, and reaction rates when synthesizing medicines."),
                ("Battery Storage & Materials Engineering", f"Modern lithium-ion batteries and polymers depend directly on {topic} to control electron transfer and structural stability.")
            ]
        if any(k in s_low for k in ["operating system", "scheduling", "cpu", "process", "deadlock", "algorithm", "sorting", "database", "network", "dfa", "computer"]):
            return [
                ("Smartphones, Cloud Servers & Compilers", f"Modern operating systems and compilers use {topic} to keep dozens of background apps responsive and execute tasks without freezing."),
                ("High-Traffic Web Services & Databases", f"Distributed cloud platforms apply {topic} to minimize latency, prevent resource deadlocks, and scale to millions of concurrent requests.")
            ]
        if any(k in s_low for k in ["math", "calculus", "derivative", "integral", "matrix", "quadratic", "probability"]):
            return [
                ("Navigation GPS, Economics & Machine Learning", f"{topic} powers gradient optimization in AI training, instantaneous speed tracking in navigation, and financial risk modeling."),
                ("Structural Engineering & Signal Processing", f"Civil and electrical engineers rely on {topic} to optimize bridge load curves and filter noisy real-world signals.")
            ]
        if any(k in s_low for k in ["software", "sepm", "research", "testing", "agile"]):
            return [
                ("Product Telemetry & Engineering Teams", f"Software teams use {topic} to diagnose user drop-offs with quantitative metrics while interviewing developers to fix workflow bottlenecks."),
                ("Safety-Critical Systems & Release Engineering", f"Applying {topic} prevents costly production defects before software reaches millions of users.")
            ]
        return [
            (f"Applied Practice in {subject}", f"Professionals and researchers in {subject} apply the principles of {topic} to analyze real systems, test predictions, and build reliable solutions."),
            (f"Everyday Problem Solving", f"Understanding {topic} helps explain why everyday systems behave predictably and what breaks down when key conditions are violated.")
        ]

    def _generate_pedagogical_lesson(
        self, topic: str, subject: str, academic_level: str,
        language_code: str, mode: str, grounding_text: str, grounding_source: Optional[str]
    ) -> Dict[str, Any]:
        """
        Generates a distinct, teacher-like lesson in English first from the actual source material,
        then translates the COMPLETE lesson (headings, body, examples, quiz prompts) when language != 'en'.
        """
        source_text = grounding_text.strip()
        parsed = self._parse_source_structure(source_text) if source_text else {
            "lines": [], "subtopics": [], "definitions": [], "formulas": [], "processes": [], "sentences": []
        }

        defs = parsed["definitions"] or parsed["sentences"][:2]
        formulas = parsed["formulas"]
        procs = parsed["processes"] or parsed["sentences"][2:6]
        all_sents = parsed["sentences"]
        subtopics = parsed["subtopics"]

        core_def = defs[0] if defs else f"{topic} is a core concept in {subject} governing how its key elements interact."
        secondary_points = all_sents[1:8] if len(all_sents) > 1 else [core_def]

        # Build genuinely different content per mode (adaptive to source material length)
        if mode == "simple":
            mode_label = "Simple Intuition"
            summary = f"Beginner-friendly, step-by-step introduction to {topic} in plain everyday language."
            simple_steps = "\n".join([f"{i+1}. {s}" for i, s in enumerate(secondary_points[:4])])
            rw_pair = self._get_realworld_examples_for_subject(topic, subject)[0]
            term_note = f"- **Key Definition in Plain Words:** {core_def}"
            formula_note = f"\n- **Main Rule to Remember:** `{formulas[0]}` — think of this as the shorthand recipe connecting the main quantities." if formulas else ""

            content = f"""### 🌱 Let's Learn {topic} Simply
Welcome! Let's understand **{topic}** together without any confusing jargon.

#### Why Does This Matter?
{rw_pair[1]}

#### Step-by-Step Intuition
{term_note}{formula_note}

#### Breaking It Down Into Small Steps
{simple_steps}

#### Relatable Everyday Picture
- **{rw_pair[0]}:** {rw_pair[1]}

> **Quick Check:** Before moving on, can you put the main idea of **{topic}** into one short sentence in your own words?"""
            check_q = f"In one simple sentence, what is the main idea of {topic}?"

        elif mode == "detailed":
            mode_label = "Detailed Masterclass"
            summary = f"Complete, structured masterclass on {topic} covering definitions, step-by-step mechanisms, formulas, and summary."
            subtopic_block = "\n".join([f"- **{st}**" for st in subtopics[:6]]) if subtopics else f"- Core principles and mechanisms of {topic}"
            full_breakdown = "\n".join([f"- {s}" for s in all_sents[:18]]) if all_sents else f"- {core_def}"
            formula_section = "\n#### Mathematical & Formal Expressions\n" + "\n".join([f"- `{f}`" for f in formulas[:6]]) if formulas else ""
            rw_list = self._get_realworld_examples_for_subject(topic, subject)
            apps_block = "\n".join([f"- **{name}:** {desc}" for name, desc in rw_list])

            content = f"""### 🔍 Complete Guide to {topic}

#### 1. Core Definition & Purpose
{core_def}

#### 2. Key Subtopics Covered
{subtopic_block}

#### 3. Step-by-Step Conceptual Explanation
{full_breakdown}
{formula_section}

#### 4. Practical Applications & Relationships
{apps_block}

#### 5. Advantages, Limitations & Key Takeaways
- **Strength:** Provides a reliable framework in {subject} for predicting system behavior and solving structured problems.
- **Boundary Condition / Limitation:** Always check the underlying assumptions and units stated in your material before applying a rule to extreme cases.
- **Concluding Summary:** Mastering {topic} connects foundational definitions directly to problem-solving and higher-level topics in {subject}."""
            check_q = f"Which condition or step in {topic} is most critical for the mechanism to hold true?"

        elif mode == "realworld":
            mode_label = "Real-World Applications"
            summary = f"How {topic} operates in real-world engineering, science, and everyday situations."
            rw_list = self._get_realworld_examples_for_subject(topic, subject)
            examples_md = "\n\n".join([f"#### {i+1}. {title_ex}\n{desc_ex}" for i, (title_ex, desc_ex) in enumerate(rw_list)])

            content = f"""### 🌍 Real-World Meaning of {topic}

#### First, The Core Principle
{core_def}

{examples_md}

#### What Would Happen If This Concept Did Not Exist?
Without the principles of **{topic}**, engineers and scientists in {subject} could not reliably predict outcomes, leading to unstable designs, trial-and-error guesswork, and unsafe real-world systems.

#### Practical Challenges in the Real World
- Real environments introduce friction, noise, resource limits, and imperfect conditions that require careful calibration beyond idealized textbook assumptions."""
            check_q = f"Can you think of one place in your daily life where {topic} is actively working right now?"

        elif mode == "technical":
            mode_label = "Technical Specifications"
            summary = f"Formal academic definitions, technical terminology, mechanisms, and boundary conditions for {topic}."
            tech_points = "\n".join([f"- {s}" for s in (defs + secondary_points)[:8]])
            eq_block = "\n".join([f"- `{f}`" for f in formulas[:6]]) if formulas else f"- Formal logical and structural specification of {topic} within {subject}."

            content = f"""### 📐 Technical & Academic Specification: {topic}

#### 1. Formal Definition & Domain
- **Discipline:** {subject} ({academic_level.upper()} Level)
- **Formal Statement:** {core_def}

#### 2. Technical Foundations & Internal Mechanism
{tech_points}

#### 3. Governing Equations & Formal Expressions
{eq_block}

#### 4. Boundary Conditions & Technical Limitations
- Predictions remain valid only within the defined domain constraints and standard assumptions of {subject}."""
            check_q = f"What are the formal variables or boundary conditions required in {topic}?"

        elif mode == "exam":
            mode_label = "Exam Preparation Guide"
            summary = f"Structured 2-mark, 5-mark, and 10-mark examination answers grounded in {topic}."
            pts_5 = "\n".join([f"{i+1}. {s}" for i, s in enumerate(secondary_points[:5])])
            pts_10 = "\n".join([f"- {s}" for s in all_sents[:10]])
            eq_line = f"\n**Key Formula / Rule:** `{formulas[0]}`" if formulas else ""

            content = f"""### 📝 Examination Preparation: {topic}

#### 2-Mark Answer Format (Short & Precise)
- **Definition:** {core_def}{eq_line}

#### 5-Mark Answer Format (Structured Explanation)
1. **Statement:** {core_def}
{pts_5}
- **Diagram / Example:** Sketch the labeled process or diagram relevant to {topic} and cite one concrete application.

#### 10-Mark Answer Format (Comprehensive Long Answer)
- **Introduction & Definition:** {core_def}
- **Detailed Points from Your Material:**
{pts_10}
- **Conclusion:** Summarize the significance and practical scope of {topic} in {subject}."""
            check_q = f"If {topic} appears as a 5-mark question, which definition and key points must you write first?"

        else:  # mathematical / derivations
            mode_label = "Derivations & Quantitative Analysis"
            summary = f"Step-by-step mathematical formulas, variable substitutions, and quantitative reasoning for {topic}."
            if formulas:
                steps_md = "\n".join([f"1. **Expression {i+1}:** `{f}` — preserves the quantitative relationship between the variables in {topic}." for i, f in enumerate(formulas[:6])])
                content = f"""### ∑ Mathematical & Quantitative Breakdown: {topic}

#### 1. Governing Formulas from Your Material
{steps_md}

#### 2. Step-by-Step Reasoning & Substitutions
{chr(10).join([f"- {s}" for s in procs[:6]])}

#### 3. Final Highlighted Result
> **Result:** `{formulas[-1]}` — always verify SI units and variable definitions before substituting numerical values."""
            else:
                content = f"""### ∑ Mathematical & Logical Analysis: {topic}

> **Note:** Your uploaded material for **{topic}** is primarily conceptual/theoretical and does not contain a formal mathematical derivation. Rather than inventing unrelated equations, here is its structured logical framework:

#### Formal Logical Relationships
{chr(10).join([f"- {s}" for s in secondary_points[:6]])}"""
            check_q = f"What happens to the final outcome in {topic} if one of the primary input factors changes?"

        title = f"{topic} — {mode_label}"
        encouragement = "You're doing great! Ask any follow-up question or switch modes anytime—learn at your own pace."
        suggestions = [
            f"Give me another simple example of {topic}",
            f"How do I write a 5-mark exam answer on {topic}?",
            f"What are common mistakes students make in {topic}?"
        ]

        # Full multilingual translation when language != 'en'
        translation_warning = None
        if language_code != "en":
            try:
                content = translation_service.translate_markdown(content, language_code)
                meta_in = [title, summary, encouragement, check_q] + list(suggestions)
                meta_out = translation_service.translate_batch(meta_in, language_code)
                title, summary, encouragement, check_q = meta_out[0], meta_out[1], meta_out[2], meta_out[3]
                suggestions = meta_out[4:]
            except Exception as e:
                print(f"Lesson translation warning ({language_code}): {e}")
                translation_warning = f"Translation service unavailable ({str(e)[:60]}). Please retry."

        res = {
            "title": title,
            "summary": summary,
            "content": content,
            "encouragement": encouragement,
            "checkQuestion": check_q,
            "followUpSuggestions": suggestions
        }
        if translation_warning:
            res["translationWarning"] = translation_warning
        return res

    def _grounded_answer_doubt(self, topic: str, question: str, language: str, mode: str, lesson_content: str = "") -> str:
        q_low = question.lower()
        relevant_snippet = ""
        if lesson_content:
            q_words = set(re.findall(r'\w+', q_low))
            lines = [ln.strip() for ln in lesson_content.split("\n") if len(ln.strip()) > 20 and not ln.strip().startswith("#")]
            scored = []
            for ln in lines:
                ln_words = set(re.findall(r'\w+', ln.lower()))
                scored.append((len(q_words.intersection(ln_words)), ln))
            scored.sort(key=lambda x: x[0], reverse=True)
            if scored:
                relevant_snippet = scored[0][1].replace("**", "")

        if "don't understand" in q_low or "confused" in q_low or "ಅರ್ಥವಾಗಲಿಲ್ಲ" in q_low or "ಗೊತ್ತಾಗಲಿಲ್ಲ" in q_low:
            base = f"No problem at all! It is completely normal to need another explanation. Let's look at '{topic}' step by step: {relevant_snippet}"
        else:
            base = f"Great question about {topic}! Based on your material: {relevant_snippet or 'Let us break down this step carefully together.'}"

        if language != "en":
            try:
                return translation_service.translate_text(base, language)
            except Exception:
                return base
        return base


ai_teaching_service = AITeachingService()
