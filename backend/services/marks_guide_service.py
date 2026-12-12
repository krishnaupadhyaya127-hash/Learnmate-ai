import json
import httpx
from typing import Dict, Any, Optional
from backend.config import GEMINI_API_KEY, GEMINI_MODEL
from backend.services.translation_service import translation_service

class MarksGuideService:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.model = GEMINI_MODEL

    def get_content_guide(self, topic: str, marks: int, subject: str = "General", language: str = "en") -> Dict[str, Any]:
        """Provides exact exam content length, structure, model answer, and mark distribution for any entered marks."""
        # Standard mark tiers: 1, 2, 3, 5, 10
        marks = max(1, min(15, marks))

        if self.api_key and len(self.api_key.strip()) > 5:
            try:
                return self._generate_with_gemini(topic, marks, subject, language)
            except Exception:
                return self._generate_rule_based(topic, marks, subject, language)
        else:
            return self._generate_rule_based(topic, marks, subject, language)

    def _generate_with_gemini(self, topic: str, marks: int, subject: str, language: str) -> Dict[str, Any]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        prompt = f"""You are an expert exam strategist and evaluator for Indian board and university exams (CBSE, State Boards, PUC, Engineering).
Topic: '{topic}'
Subject: '{subject}'
Target Marks: {marks} Marks
Language: {language}

Provide a structured JSON guide for a student showing exactly how much content to write to get full {marks}/{marks} marks:
Return JSON:
{{
  "topic": "{topic}",
  "marks": {marks},
  "recommendedWordCount": "e.g. 120-150 words",
  "expectedPages": "e.g. 1 full page or 5-6 lines",
  "recommendedTimeMinutes": 7,
  "keyChecklist": ["item 1 to include", "item 2", "item 3"],
  "markingRubric": [
    {{"component": "Formal Statement / Definition", "marks": 1}},
    {{"component": "Derivation / Key Steps", "marks": 2}},
    {{"component": "Labeled Diagram / Graph", "marks": 1}},
    {{"component": "Real-world Application / Unit", "marks": 1}}
  ],
  "modelAnswer": "Rich markdown model answer showing exact bullet points, bold keywords, formulas, and headings that fetch full marks."
}}"""

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"}
        }
        with httpx.Client(timeout=25.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            raw = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(raw)

    def _generate_rule_based(self, topic: str, marks: int, subject: str, language: str) -> Dict[str, Any]:
        """Generates clear, realistic exam structuring for any custom topic entered."""
        if marks <= 2:
            word_count = "30 – 50 words (3 to 4 lines)"
            pages = "Quarter page (crisp, precise, no intro/fluff)"
            time_mins = 2
            checklist = [
                "1 clear statement or definition in quotes",
                "Key formula or equation with SI units",
                "Mention 1 key condition or value (if applicable)"
            ]
            rubric = [
                {"component": "Accurate definition / statement", "marks": 1},
                {"component": "Formula, symbol meaning & SI unit", "marks": 1 if marks == 2 else 0.5}
            ]
            model_answer = f"""**Definition / Statement (1 Mark):**
State the core law or definition directly without unnecessary introductory sentences.
> *"{topic} is defined as the principle where the primary variable changes in direct proportion to the applied input under standard conditions."*

**Key Equation & Unit (1 Mark):**
- Mathematical Formula: Write standard formula clearly (e.g. $F = m \\cdot a$ or relevant equation).
- SI Unit: State the standard SI unit (e.g. Newtons, Joules, or $m/s^2$).
- *Pro Tip:* Never write long paragraphs for 2 marks. Examiners look for the keyword and the formula."""

        elif marks <= 4:
            word_count = "60 – 90 words (6 to 8 lines)"
            pages = "Half a page"
            time_mins = 4
            checklist = [
                "Precise scientific statement/definition",
                "Mathematical equation with each term identified",
                "1 concrete real-world example or quick sketch diagram"
            ]
            rubric = [
                {"component": "Statement / Conceptual definition", "marks": 1},
                {"component": "Equation with notation explanation", "marks": 1},
                {"component": "Example or labeled diagram", "marks": 1}
            ]
            model_answer = f"""### 1. Statement / Definition (1 Mark)
State the fundamental principle clearly:
> *"{topic} governs the direct interaction between the active parameters of the system."*

### 2. Mathematical Expression (1 Mark)
Write the equation cleanly with all symbols labeled:
- Formula: $\\text{{Equation}}$
- Where:
  - Variable 1 = Description & SI Unit
  - Variable 2 = Description & SI Unit

### 3. Concrete Example / Application (1 Mark)
- **Real-World Application:** Give a quick 1-line real life scenario (e.g. vehicle braking, catching a cricket ball, or binary search dividing an array in half).
- *Pro Tip:* Use numbered points instead of a continuous paragraph so the examiner can award each mark immediately!"""

        elif marks <= 7:
            word_count = "120 – 180 words"
            pages = "1 full page"
            time_mins = 7
            checklist = [
                "Formal Law / Principle statement in quotes",
                "Step-by-step mathematical derivation with reasoning",
                "Neat labeled diagram / schematic / graph in pencil box",
                "2 practical applications or implications"
            ]
            rubric = [
                {"component": "Statement & Definition", "marks": 1},
                {"component": "Step-by-step derivation & equations", "marks": 2},
                {"component": "Neat labeled diagram or graph", "marks": 1},
                {"component": "Real-world applications & special cases", "marks": 1}
            ]
            model_answer = f"""### 1. Statement & Law (1 Mark)
Begin with the formal statement highlighted in a block:
> *"{topic} states that the rate of change is directly governed by the applied parameters in the direction of the interaction."*

### 2. Labeled Diagram / Schematic (1 Mark)
*(Draw a neat pencil diagram with clear arrows and labeled components in a boxed frame on the right side of the page).*

### 3. Step-by-Step Derivation (2 Marks)
- **Step 1:** State the starting fundamental relation.
- **Step 2:** Express change over time:
  $$\\Delta P / \\Delta t$$
- **Step 3:** Substitute constants to arrive at the final formula:
  $$\\text{{Final Formula}}$$
- **Step 4:** State SI units clearly.

### 4. Practical Applications & Significance (1 Mark)
1. **Application 1:** Daily life or industrial example clearly explained in 1 line.
2. **Application 2:** Safety mechanism or engineering implementation.
- *Pro Tip:* Underline key terms like 'inversely proportional', 'constant mass', or 'boundary limits' with a pencil!"""

        else: # 8 to 15 Marks (Essay / Long Answer)
            word_count = "250 – 350 words"
            pages = "2 to 2.5 pages"
            time_mins = 15
            checklist = [
                "Formal definition & historical context",
                "Complete rigorous derivation with intermediate steps",
                "Fully labeled diagram with coordinate axes or component arrows",
                "Special cases & boundary conditions (e.g. Case 1: when input = 0, Case 2: maximum limit)",
                "Solved numerical or detailed industrial application",
                "Summary / Conclusion"
            ]
            rubric = [
                {"component": "Introduction & Formal Statement", "marks": 2},
                {"component": "Comprehensive Derivation & Mathematical Proof", "marks": 4},
                {"component": "Diagram / Graph with Analysis", "marks": 2},
                {"component": "Special Cases & Boundary Conditions", "marks": 1},
                {"component": "Numerical Problem / Real-world Application", "marks": 1}
            ]
            model_answer = f"""### 1. Introduction & Statement (2 Marks)
Provide a clear opening paragraph introducing why {topic} is fundamental to {subject}, followed by the exact formal law.

### 2. Comprehensive Labeled Diagram (2 Marks)
Draw a large, clear diagram showing:
- Initial state, intermediate action, and final state.
- Coordinate axes and vector directions.

### 3. Complete Mathematical Derivation (4 Marks)
Lay out each step with its justification:
- **Assumption:** Let mass/parameters remain constant.
- **First Principles:** State the initial differential or algebraic relation.
- **Calculus / Algebraic Integration:**
  $$\\int dF = m \\int a \\, dt$$
- **Final Result:** Box the final equation prominently.

### 4. Special Cases & Boundary Conditions (1 Mark)
- **Case I:** When external parameter = 0 (demonstrating equilibrium).
- **Case II:** When parameters approach infinity or speed of light (limits of applicability).

### 5. Practical Engineering Application or Solved Numerical (1 Mark)
Walk through a standard 2-step numerical calculation with given values, formula substitution, and final answer with correct SI units."""

        if language != "en":
            try:
                meta_items = [word_count, pages] + checklist + [r["component"] for r in rubric]
                tr_meta = translation_service.translate_batch(meta_items, language)
                word_count = tr_meta[0]
                pages = tr_meta[1]
                c_end = 2 + len(checklist)
                checklist = tr_meta[2:c_end]
                for i, r_comp in enumerate(tr_meta[c_end:]):
                    rubric[i]["component"] = r_comp
                model_answer = translation_service.translate_markdown(model_answer, language)
            except Exception as e:
                print(f"Marks guide translation warning: {e}")

        return {
            "topic": topic,
            "marks": marks,
            "recommendedWordCount": word_count,
            "expectedPages": pages,
            "recommendedTimeMinutes": time_mins,
            "keyChecklist": checklist,
            "markingRubric": rubric,
            "modelAnswer": model_answer
        }

marks_guide_service = MarksGuideService()
