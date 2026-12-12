import os
import re
import sys
import uuid
import json
import io
import shutil
import subprocess
import base64
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import pypdf
from PIL import Image, ImageStat, ImageOps
import httpx
from backend.config import UPLOAD_DIR, SAMPLE_DIR, DATA_DIR, GEMINI_API_KEY, GEMINI_MODEL
from backend.database import get_connection

MAX_FILES_PER_UPLOAD = 15
MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB per file


class DocumentService:
    def __init__(self):
        self.upload_dir = UPLOAD_DIR
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.api_key = GEMINI_API_KEY
        self._mac_ocr_bin = DATA_DIR / "mac_ocr"
        self.ensure_sample_documents()

    def set_api_key(self, api_key: str):
        self.api_key = api_key

    def ensure_sample_documents(self):
        """Seed initial reference curriculum documents if not present."""
        sample_files = [
            {
                "id": "sample-physics-newton",
                "title": "PU Physics - Chapter 4: Laws of Motion & Momentum",
                "filename": "PU_Physics_Laws_of_Motion.txt",
                "filetype": "text/plain",
                "content": """CHAPTER 4: LAWS OF MOTION

4.1 Introduction & Aristotle's Fallacy
In ancient times, Aristotle stated that an external force is always required to keep a body in uniform motion. Galileo Galilei demonstrated that an object in motion will remain in motion if no net external force acts upon it.

4.2 Newton's First Law of Motion (Law of Inertia)
Every body continues to be in its state of rest or of uniform motion in a straight line unless compelled by an external unbalanced force. Inertia is the inherent property of a body to resist changes in its state of motion. Mass is a quantitative measure of inertia.

4.3 Momentum
The linear momentum (p) of a body is defined as the product of its mass (m) and its velocity (v):
Formula: p = m * v
Momentum is a vector quantity pointing in the direction of velocity. SI unit: kg m/s.

4.4 Newton's Second Law of Motion
The rate of change of linear momentum of a body is directly proportional to the applied unbalanced force and takes place in the direction in which the force acts.
Mathematical Derivation:
F = dp / dt
Since p = m * v, if mass is constant:
F = d(mv)/dt = m * (dv/dt) = m * a
Therefore, F = m * a.
SI Unit: Newton (N), where 1 N = 1 kg m/s^2.

4.5 Newton's Third Law of Motion
To every action, there is always an equal and opposite reaction.
F_AB = - F_BA"""
            },
            {
                "id": "sample-math-calculus",
                "title": "Mathematics - Differential Calculus: Limits and Derivatives",
                "filename": "Calculus_Derivatives_Intro.txt",
                "filetype": "text/plain",
                "content": """UNIT 3: DIFFERENTIAL CALCULUS & DERIVATIVES

1. The Concept of Rate of Change
In algebra, we calculate average rate of change between two distinct points:
Average Slope = (f(x2) - f(x1)) / (x2 - x1)
In differential calculus, we want the instantaneous rate of change at an exact single instant.

2. Definition of Derivative from First Principles
Let f(x) be a real-valued function. The derivative f'(x) or dy/dx is the limit of the difference quotient as delta x approaches zero:
f'(x) = lim (h -> 0) [ f(x + h) - f(x) ] / h
Geometric Meaning:
The derivative f'(x) represents the exact slope of the tangent line to the curve y = f(x) at any point x.

3. Standard Derivative Rules:
- Power Rule: d/dx [x^n] = n * x^(n - 1)
- Product Rule: d/dx [u * v] = u * (dv/dx) + v * (du/dx)
- Quotient Rule: d/dx [u / v] = [ v*(du/dx) - u*(dv/dx) ] / (v^2)
- Chain Rule: d/dx [f(g(x))] = f'(g(x)) * g'(x)"""
            },
            {
                "id": "sample-cs-algorithms",
                "title": "Engineering Computer Science - Data Structures: Sorting & Binary Search Trees",
                "filename": "CS_Data_Structures_Sorting.txt",
                "filetype": "text/plain",
                "content": """MODULE 2: SORTING ALGORITHMS & BINARY SEARCH TREES

1. Introduction to Sorting
Sorting is the process of arranging data elements in a specific order (ascending or descending).

2. Bubble Sort
Compares adjacent elements and swaps them if they are in the wrong order.
Time Complexity: Best Case O(n) when sorted, Average and Worst Case O(n^2).

3. Merge Sort (Divide and Conquer)
Divides the array into two halves, recursively sorts both halves, and merges the sorted halves.
Recurrence Relation: T(n) = 2T(n/2) + O(n)
Time Complexity: O(n log n) in all cases.

4. Binary Search Trees (BST)
All values in the left subtree are strictly LESS than the node's value; all values in the right subtree are strictly GREATER than the node's value."""
            }
        ]

        conn = get_connection()
        cursor = conn.cursor()
        for doc in sample_files:
            cursor.execute("SELECT id FROM documents WHERE id = ?", (doc["id"],))
            if not cursor.fetchone():
                chapters = self._extract_chapters_from_text(doc["content"])
                cursor.execute("""
                INSERT INTO documents (id, user_id, title, filename, filepath, filetype, extracted_text, chapters_json, word_count, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    doc["id"],
                    "system",
                    doc["title"],
                    doc["filename"],
                    "sample",
                    doc["filetype"],
                    doc["content"],
                    json.dumps(chapters),
                    len(doc["content"].split()),
                    datetime.now(timezone.utc).isoformat()
                ))
        conn.commit()
        conn.close()

    def _extract_chapters_from_text(self, text: str) -> List[Dict[str, Any]]:
        """Parses headings, chapters and topics from structured educational text."""
        lines = text.split("\n")
        chapters = []
        current_chapter = None
        current_topics = []

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue

            if re.match(r'^(CHAPTER|UNIT|MODULE|SECTION|PART|\d+\.)\s+', line_str, re.IGNORECASE) or line_str.startswith("## "):
                clean_ch = re.sub(r'^#+\s*', '', line_str).strip()
                if current_chapter:
                    chapters.append({
                        "chapter": current_chapter,
                        "topics": current_topics if current_topics else [current_chapter]
                    })
                current_chapter = clean_ch[:100]
                current_topics = []
            elif re.match(r'^(\d+\.\d+|[A-Z]\.|\-|\*|###)\s+', line_str):
                topic_title = re.sub(r'^(\d+\.\d+|[A-Z]\.|\-|\*|#+)\s+', '', line_str).replace("**", "").strip()
                if 3 < len(topic_title) < 90:
                    current_topics.append(topic_title)

        if current_chapter:
            chapters.append({
                "chapter": current_chapter,
                "topics": current_topics if current_topics else [current_chapter]
            })

        if not chapters:
            inferred_topic, _ = self._infer_topic_and_subject_from_text(text)
            chapters.append({
                "chapter": inferred_topic,
                "topics": [inferred_topic]
            })

        return chapters

    def _infer_topic_and_subject_from_text(self, text: str, requested_title: Optional[str] = None) -> Tuple[str, str]:
        """
        Infers the actual academic subject and topic strictly from the extracted text content.
        Never uses filenames or file extensions as the primary source.
        """
        t_low = text.lower()

        # Subject keyword scoring based on actual educational content
        subject_scores = {
            "Physics": [
                "newton", "momentum", "force", "acceleration", "velocity", "inertia", "friction",
                "ohm", "voltage", "resistor", "current", "circuit", "kirchhoff", "magnetic",
                "thermodynamics", "entropy", "optics", "wavelength", "refraction", "gravitation",
                "kinetic energy", "potential energy", "work done", "f = ma", "m/s"
            ],
            "Chemistry": [
                "atom", "molecule", "covalent", "ionic", "electron", "proton", "neutron",
                "periodic table", "valency", "acid", "base", "ph ", "titration", "molarity",
                "reaction", "catalyst", "enthalpy", "gibbs", "orbital", "hybridization",
                "organic", "alkane", "alkene", "benzene", "oxidation", "reduction", "redox"
            ],
            "Mathematics": [
                "derivative", "integral", "calculus", "limit", "differentiation", "dy/dx",
                "matrix", "determinant", "eigenvalue", "quadratic", "parabola", "trigonometry",
                "sin", "cos", "tan", "probability", "theorem", "polynomial", "vector space",
                "differential equation", "laplace", "fourier"
            ],
            "Computer Science": [
                "algorithm", "sorting", "bubble sort", "merge sort", "quick sort", "binary tree",
                "operating system", "process", "thread", "deadlock", "paging", "semaphore",
                "cpu scheduling", "virtual memory", "dfa", "nfa", "automata", "turing",
                "database", "sql", "normalization", "compiler", "network", "tcp/ip", "time complexity"
            ],
            "Software Engineering": [
                "sepm", "sdlc", "agile", "waterfall", "engineering research", "descriptive research",
                "analytical research", "applied research", "fundamental research", "quantitative",
                "qualitative", "software testing", "requirements engineering", "uml"
            ],
            "Biology": [
                "photosynthesis", "chlorophyll", "chloroplast", "cell", "mitochondria", "dna",
                "rna", "genetics", "chromosome", "enzyme", "respiration", "atp", "neuron",
                "ecosystem", "mitosis", "meiosis", "taxonomy"
            ],
        }

        best_subject = "General Academics"
        best_score = 0
        for subj, keywords in subject_scores.items():
            score = sum(1 for kw in keywords if kw in t_low)
            if score > best_score:
                best_score = score
                best_subject = subj

        # Extract meaningful title from headings or first non-trivial academic line
        if requested_title and requested_title.strip():
            clean_req = requested_title.strip()
            if not re.search(r'\.(jpg|jpeg|png|webp|pdf|txt)$', clean_req, re.IGNORECASE):
                return clean_req, best_subject

        lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
        for ln in lines[:12]:
            if re.match(r'^(\[?Page\s+\d+|---+)', ln, re.IGNORECASE):
                continue
            cleaned = re.sub(r'^(#+\s*|chapter\s+\d+\s*[:\-]?|unit\s+\d+\s*[:\-]?|\d+\.\s*)', '', ln, flags=re.IGNORECASE)
            cleaned = cleaned.replace("**", "").strip(" :-•*")
            if 5 <= len(cleaned) <= 85 and re.search(r'[a-zA-Z]{3,}', cleaned):
                return cleaned, best_subject

        # Fallback: first sentence snippet
        words = [w for w in re.findall(r"[A-Za-z0-9'+=-]+", text) if len(w) > 1]
        if words:
            return " ".join(words[:7]), best_subject
        return "Uploaded Study Notes", best_subject

    def _is_image_blank_or_unreadable(self, img: Image.Image) -> bool:
        """Checks if an image is blank, solid color, or lacks visual contrast."""
        gray = ImageOps.grayscale(img)
        stat = ImageStat.Stat(gray)
        # Standard deviation < 3.0 means virtually uniform color (blank page)
        if stat.stddev[0] < 3.0:
            return True
        return False

    def _run_mac_vision_ocr(self, image_path: Path) -> str:
        """Runs native macOS Apple Vision OCR if on Darwin and Swift is available."""
        if sys.platform != "darwin":
            return ""
        swift_src = Path(__file__).resolve().parent / "mac_ocr.swift"
        if not swift_src.exists():
            return ""

        try:
            if not self._mac_ocr_bin.exists():
                cache_dir = DATA_DIR / "swift_cache"
                cache_dir.mkdir(parents=True, exist_ok=True)
                subprocess.run(
                    ["swiftc", "-module-cache-path", str(cache_dir), str(swift_src), "-o", str(self._mac_ocr_bin)],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
            if self._mac_ocr_bin.exists():
                proc = subprocess.run(
                    [str(self._mac_ocr_bin), str(image_path)],
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
                if proc.returncode == 0 and proc.stdout.strip():
                    return proc.stdout.strip()
        except Exception as e:
            print(f"macOS Vision OCR error: {e}")
        return ""

    def _run_tesseract_ocr(self, image_path: Path) -> str:
        """Fast multi-pass Tesseract OCR bounded for low-CPU cloud containers (downscales >1600px, max 3 passes)."""
        tess = shutil.which("tesseract")
        if not tess:
            return ""
        import time as _time
        t_start = _time.monotonic()

        def _exec_tess(target: Path, psm: str) -> str:
            if _time.monotonic() - t_start > 14.0:
                return ""
            try:
                proc = subprocess.run(
                    [tess, str(target), "stdout", "--psm", psm],
                    capture_output=True,
                    text=True,
                    timeout=8,
                )
                return proc.stdout.strip() if proc.returncode == 0 else ""
            except Exception:
                return ""

        best_text = ""
        tmp_path = image_path.parent / f"_ocr_prep_{image_path.stem}.png"
        try:
            with Image.open(image_path) as im:
                try:
                    im = ImageOps.exif_transpose(im)
                except Exception:
                    pass
                gray = ImageOps.grayscale(im)
                # Downscale huge phone camera photos (>1600px) so 0.1-CPU Render finishes in ~2-4s instead of 30s+
                if gray.width > 1600 or gray.height > 2000:
                    gray.thumbnail((1600, 2000), Image.Resampling.LANCZOS)
                elif gray.width < 900:
                    scale = min(3, max(2, int(1200 / max(1, gray.width))))
                    gray = gray.resize((gray.width * scale, gray.height * scale), Image.Resampling.LANCZOS)

                prep = ImageOps.autocontrast(gray, cutoff=1)
                prep.save(tmp_path, format="PNG")

                # Pass 1: --psm 6 (uniform block of printed/handwritten notes)
                out1 = _exec_tess(tmp_path, "6")
                if len(out1) >= 25:
                    return out1
                best_text = out1

                # Pass 2: --psm 3 (auto page segmentation for multi-column/tables)
                out2 = _exec_tess(tmp_path, "3")
                if len(out2) > len(best_text):
                    best_text = out2
                if len(best_text) >= 25:
                    return best_text

                # Pass 3: Dark-mode screenshot inversion (only if dark background)
                if ImageStat.Stat(gray).mean[0] < 125:
                    inv = ImageOps.autocontrast(ImageOps.invert(gray), cutoff=1)
                    inv.save(tmp_path, format="PNG")
                    out3 = _exec_tess(tmp_path, "6")
                    if len(out3) > len(best_text):
                        best_text = out3
        except Exception as e:
            print(f"Tesseract OCR error: {e}")
            raw_fallback = _exec_tess(image_path, "6")
            if len(raw_fallback) > len(best_text):
                best_text = raw_fallback
        finally:
            if tmp_path.exists():
                try:
                    tmp_path.unlink()
                except Exception:
                    pass
        return best_text

    def _run_rapidocr(self, image_path: Path) -> str:
        """Pure-Python ONNX OCR fallback for Linux/Render environments without system tesseract."""
        try:
            from rapidocr_onnxruntime import RapidOCR
            if not hasattr(self, "_rapid_ocr_engine") or self._rapid_ocr_engine is None:
                self._rapid_ocr_engine = RapidOCR()
            result, _ = self._rapid_ocr_engine(str(image_path))
            if result:
                lines = [str(item[1]).strip() for item in result if len(item) >= 2 and str(item[1]).strip()]
                return "\n".join(lines).strip()
        except Exception as e:
            print(f"RapidOCR error: {e}")
        return ""

    def _run_gemini_vision_ocr(self, file_bytes: bytes, mime: str) -> str:
        """Uses Gemini Multimodal Vision to transcribe handwritten/printed notes & diagrams."""
        active_key = self.api_key or os.environ.get("GEMINI_API_KEY", "")
        if not active_key or len(active_key.strip()) < 10:
            return ""

        try:
            b64_data = base64.b64encode(file_bytes).decode("utf-8")
            prompt = (
                "You are a precise academic OCR and document intelligence system.\n"
                "Transcribe ALL readable text, headings, definitions, mathematical equations, and diagram labels from this educational image.\n"
                "CRITICAL RULES:\n"
                "1. Do NOT describe the image format, resolution, or file type (never say 'This is a JPEG/PNG image').\n"
                "2. Preserve exact formulas, symbols, and logical structure.\n"
                "3. If the image is blank or completely unreadable, respond ONLY with: UNREADABLE_CONTENT\n"
                "4. Do NOT invent or hallucinate content that is not present in the image."
            )
            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {"inlineData": {"mimeType": mime, "data": b64_data}}
                    ]
                }]
            }
            candidate_models = []
            for m in (GEMINI_MODEL, "gemini-2.5-flash", "gemini-1.5-flash"):
                if m and m not in candidate_models:
                    candidate_models.append(m)
            with httpx.Client(timeout=30.0) as client:
                for model_name in candidate_models:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={active_key}"
                    resp = client.post(url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                        if "UNREADABLE_CONTENT" in text:
                            return ""
                        return text
                    print(f"Gemini Vision OCR ({model_name}) status={resp.status_code}: {resp.text[:200]}")
        except Exception as e:
            print(f"Gemini Vision OCR error: {e}")
        return ""

    def _extract_image_text(self, file_bytes: bytes, saved_path: Path, filename: str) -> Dict[str, Any]:
        """
        Extracts actual educational text from an image using:
        1. Pillow validation & blank-page detection
        2. Gemini Multimodal Vision (if API key configured)
        3. Tesseract OCR (if installed)
        4. macOS Vision OCR (if on Darwin)
        Returns { 'readable': bool, 'text': str, 'ocr_provider': str, 'reason': str }
        """
        try:
            img = Image.open(io.BytesIO(file_bytes))
            img.verify()
            img = Image.open(io.BytesIO(file_bytes))
        except Exception:
            return {
                "readable": False,
                "text": "",
                "ocr_provider": "none",
                "reason": "The uploaded file could not be opened as a valid image."
            }

        if self._is_image_blank_or_unreadable(img):
            return {
                "readable": False,
                "text": "",
                "ocr_provider": "image_stat",
                "reason": "The uploaded image appears blank or lacks sufficient contrast to read any text."
            }

        ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else "jpeg"
        mime = {"png": "image/png", "webp": "image/webp", "gif": "image/gif"}.get(ext, "image/jpeg")

        def _is_valid_ocr(t: str) -> bool:
            s = (t or "").strip()
            return len(s) >= 8 and bool(re.search(r'[A-Za-z0-9\u0900-\u0D7F]{2,}', s))

        # 1. Try Gemini Vision if configured
        text = self._run_gemini_vision_ocr(file_bytes, mime)
        if _is_valid_ocr(text):
            return {"readable": True, "text": text.strip(), "ocr_provider": "gemini_vision", "reason": ""}

        # 2. Try Tesseract CLI
        text = self._run_tesseract_ocr(saved_path)
        if _is_valid_ocr(text):
            return {"readable": True, "text": text.strip(), "ocr_provider": "tesseract_ocr", "reason": ""}

        # 3. Try RapidOCR (cross-platform pure-Python ONNX OCR for Render/Linux)
        text = self._run_rapidocr(saved_path)
        if _is_valid_ocr(text):
            return {"readable": True, "text": text.strip(), "ocr_provider": "rapidocr", "reason": ""}

        # 4. Try native macOS Vision OCR
        text = self._run_mac_vision_ocr(saved_path)
        if _is_valid_ocr(text):
            return {"readable": True, "text": text.strip(), "ocr_provider": "apple_vision_ocr", "reason": ""}

        return {
            "readable": False,
            "text": "",
            "ocr_provider": "none",
            "reason": (
                "We could not read clear text or notes from this image. "
                "Please upload a sharper, well-lit photograph of your notes or a PDF document."
            )
        }

    def _merge_continuous_pages(self, page_texts: List[str]) -> str:
        """
        Combines extracted pages in their exact order while preserving sentence continuation
        across page breaks (e.g., an answer continuing from Page 1 onto Page 2).
        """
        if not page_texts:
            return ""
        if len(page_texts) == 1:
            return page_texts[0].strip()

        merged = page_texts[0].strip()
        for idx in range(1, len(page_texts)):
            nxt = page_texts[idx].strip()
            if not nxt:
                continue
            # Check if previous page ended mid-sentence (no terminal punctuation)
            if merged and merged[-1] not in ".!?:;\n" and nxt[0].islower():
                merged += " " + nxt
            else:
                merged += "\n\n" + nxt
        return merged

    def process_pdf(self, file_bytes: bytes, filename: str, user_id: str, title: Optional[str] = None) -> Dict[str, Any]:
        return self.process_multiple_files([(file_bytes, filename)], user_id, title)

    def process_image(self, file_bytes: bytes, filename: str, user_id: str, title: Optional[str] = None) -> Dict[str, Any]:
        return self.process_multiple_files([(file_bytes, filename)], user_id, title)

    def process_multiple_files(
        self,
        files_data: List[Tuple[bytes, str]],
        user_id: str,
        title: Optional[str] = None,
        client_ocr_texts: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Processes one or more uploaded files (images, PDFs, or text files) in order.
        Treats multiple images/pages as a single continuous academic submission.
        Never invents content or explains file metadata if content is unreadable.
        """
        if not files_data:
            return {"status": "error", "error": "No files were uploaded.", "readable": False}

        if len(files_data) > MAX_FILES_PER_UPLOAD:
            return {
                "status": "error",
                "error": f"You selected {len(files_data)} files, which exceeds the maximum of {MAX_FILES_PER_UPLOAD} pages per submission. Please split into smaller batches instead of discarding pages.",
                "readable": False
            }

        for f_bytes, f_name in files_data:
            if len(f_bytes) > MAX_FILE_SIZE_BYTES:
                return {
                    "status": "error",
                    "error": f"File '{f_name}' exceeds the 20 MB size limit.",
                    "readable": False
                }

        doc_id = str(uuid.uuid4())
        total_pages = len(files_data)
        page_texts: List[str] = []
        structured_pages: List[Dict[str, Any]] = []
        saved_paths: List[str] = []
        unreadable_reasons: List[str] = []
        ocr_providers_used: List[str] = []
        detected_filetype = "mixed" if total_pages > 1 else "document"
        logical_page_cursor = 1

        for idx, (f_bytes, f_name) in enumerate(files_data, start=1):
            safe_name = re.sub(r'[^A-Za-z0-9._-]', '_', f_name)
            save_path = self.upload_dir / f"{doc_id}_p{idx}_{safe_name}"
            with open(save_path, "wb") as f:
                f.write(f_bytes)
            saved_paths.append(str(save_path))

            lower_name = f_name.lower()
            client_hint = client_ocr_texts[idx - 1].strip() if client_ocr_texts and idx - 1 < len(client_ocr_texts) and client_ocr_texts[idx - 1] else ""

            if lower_name.endswith(".pdf"):
                if total_pages == 1:
                    detected_filetype = "application/pdf"
                try:
                    reader = pypdf.PdfReader(save_path)
                    pdf_pages = []
                    for p_i, page in enumerate(reader.pages):
                        p_txt = (page.extract_text() or "").strip()
                        if p_txt:
                            pdf_pages.append(p_txt)
                            structured_pages.append({
                                "page_number": logical_page_cursor,
                                "text": p_txt,
                                "extraction_method": "pypdf"
                            })
                        logical_page_cursor += 1
                    combined_pdf = self._merge_continuous_pages(pdf_pages)
                    if len(combined_pdf) >= 15:
                        page_texts.append(combined_pdf)
                        ocr_providers_used.append("pypdf")
                    elif client_hint and len(client_hint) >= 15:
                        page_texts.append(client_hint)
                        structured_pages.append({
                            "page_number": max(1, logical_page_cursor - 1),
                            "text": client_hint,
                            "extraction_method": "client_ocr"
                        })
                        ocr_providers_used.append("client_ocr")
                    else:
                        unreadable_reasons.append(
                            f"Page/PDF '{f_name}' contains no extractable text (it may be a scanned image PDF)."
                        )
                except Exception as e:
                    unreadable_reasons.append(f"Could not parse PDF '{f_name}': {str(e)}")

            elif lower_name.endswith(".txt") or lower_name.endswith(".md"):
                if total_pages == 1:
                    detected_filetype = "text/plain"
                try:
                    txt_content = f_bytes.decode("utf-8", errors="ignore").strip()
                    if len(txt_content) >= 15:
                        page_texts.append(txt_content)
                        structured_pages.append({
                            "page_number": logical_page_cursor,
                            "text": txt_content,
                            "extraction_method": "text_utf8"
                        })
                        logical_page_cursor += 1
                        ocr_providers_used.append("text_utf8")
                    else:
                        unreadable_reasons.append(f"Text file '{f_name}' has insufficient readable content.")
                except Exception as e:
                    unreadable_reasons.append(f"Could not read text file '{f_name}': {str(e)}")

            elif lower_name.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff")):
                if total_pages == 1:
                    detected_filetype = "image"
                else:
                    detected_filetype = "multi-image/notes"

                ocr_res = self._extract_image_text(f_bytes, save_path, f_name)
                if ocr_res["readable"]:
                    page_texts.append(ocr_res["text"])
                    structured_pages.append({
                        "page_number": logical_page_cursor,
                        "text": ocr_res["text"],
                        "extraction_method": ocr_res["ocr_provider"]
                    })
                    logical_page_cursor += 1
                    ocr_providers_used.append(ocr_res["ocr_provider"])
                elif client_hint and len(client_hint) >= 15:
                    page_texts.append(client_hint)
                    structured_pages.append({
                        "page_number": logical_page_cursor,
                        "text": client_hint,
                        "extraction_method": "client_ocr"
                    })
                    logical_page_cursor += 1
                    ocr_providers_used.append("client_ocr")
                else:
                    logical_page_cursor += 1
                    unreadable_reasons.append(ocr_res["reason"])
            else:
                unreadable_reasons.append(f"Unsupported file format for '{f_name}'. Please upload PDF, PNG, JPG, JPEG, WEBP, or TXT.")

        merged_text = self._merge_continuous_pages(page_texts)

        # CRITICAL RULE: Never invent content or fall back to a demo lesson when content is unreadable!
        if not merged_text or len(merged_text.strip()) < 15:
            detail_msg = unreadable_reasons[0] if unreadable_reasons else (
                "No readable educational content could be extracted from the uploaded file(s). "
                "Please upload a clearer photograph or PDF with readable text."
            )
            return {
                "id": None,
                "status": "unreadable",
                "readable": False,
                "error": detail_msg,
                "title": "Unreadable Document",
                "word_count": 0,
                "totalPages": total_pages,
                "chapters": []
            }

        # Infer actual topic and subject strictly from extracted educational content
        doc_title, inferred_subject = self._infer_topic_and_subject_from_text(merged_text, requested_title=title)
        chapters = self._extract_chapters_from_text(merged_text)
        first_filename = files_data[0][1]

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO documents (id, user_id, title, filename, filepath, filetype, extracted_text, chapters_json, word_count, indexing_status, chunk_count, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            doc_id,
            user_id,
            doc_title,
            f"{first_filename} (+{total_pages - 1} pages)" if total_pages > 1 else first_filename,
            json.dumps(saved_paths) if len(saved_paths) > 1 else saved_paths[0],
            detected_filetype,
            merged_text,
            json.dumps(chapters),
            len(merged_text.split()),
            "indexing",
            0,
            datetime.now(timezone.utc).isoformat()
        ))
        conn.commit()
        conn.close()

        # Run Structure-Aware Chunking + Multilingual Embedding + Persistent FAISS Indexing
        rag_index_info = {"status": "failed", "chunks_indexed": 0}
        try:
            from backend.services.rag_service import rag_service
            rag_index_info = rag_service.index_document(
                document_id=doc_id,
                user_id=user_id,
                pages=structured_pages,
                default_heading=doc_title
            )
        except Exception as e:
            print(f"RAG indexing warning for {doc_id}: {e}")
            conn = get_connection()
            conn.execute("UPDATE documents SET indexing_status = 'failed' WHERE id = ?", (doc_id,))
            conn.commit()
            conn.close()

        return {
            "id": doc_id,
            "title": doc_title,
            "subject": inferred_subject,
            "filename": first_filename,
            "totalPages": total_pages,
            "chapters": chapters,
            "extractedPreview": merged_text[:400],
            "word_count": len(merged_text.split()),
            "ocrProviders": list(set(ocr_providers_used)),
            "warnings": unreadable_reasons,
            "indexingStatus": "ready" if rag_index_info.get("chunks_indexed", 0) > 0 else "failed",
            "chunkCount": rag_index_info.get("chunks_indexed", 0),
            "embeddingProvider": rag_index_info.get("provider"),
            "readable": True,
            "status": "success"
        }

    def delete_document(self, doc_id: str, user_id: str) -> Dict[str, Any]:
        """Deletes a user's document, its uploaded files, and its FAISS/SQLite chunks."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, user_id, filepath FROM documents WHERE id = ? AND user_id = ?", (doc_id, user_id))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return {"deleted": False, "reason": "Document not found or unauthorized"}

        from backend.services.rag_service import rag_service
        chunks_removed = rag_service.delete_document_index(doc_id, user_id)

        cursor.execute("DELETE FROM documents WHERE id = ? AND user_id = ?", (doc_id, user_id))
        conn.commit()
        conn.close()

        # Remove uploaded files from disk if present
        try:
            fp = row["filepath"]
            paths = json.loads(fp) if fp.startswith("[") else [fp]
            for p_str in paths:
                if p_str and p_str != "sample" and Path(p_str).exists():
                    Path(p_str).unlink(missing_ok=True)
        except Exception:
            pass

        return {"deleted": True, "documentId": doc_id, "chunksRemoved": chunks_removed}

    def list_documents(self, user_id: str, include_system: bool = True) -> List[Dict[str, Any]]:
        conn = get_connection()
        cursor = conn.cursor()
        if include_system:
            cursor.execute("""
            SELECT id, user_id, title, filename, filetype, chapters_json, word_count, indexing_status, chunk_count, created_at
            FROM documents
            WHERE user_id = ? OR user_id = 'system'
            ORDER BY CASE WHEN user_id = ? THEN 0 ELSE 1 END, created_at DESC
            """, (user_id, user_id))
        else:
            cursor.execute("""
            SELECT id, user_id, title, filename, filetype, chapters_json, word_count, indexing_status, chunk_count, created_at
            FROM documents
            WHERE user_id = ?
            ORDER BY created_at DESC
            """, (user_id,))
        rows = cursor.fetchall()
        docs = []
        for r in rows:
            keys = r.keys()
            docs.append({
                "id": r["id"],
                "userId": r["user_id"],
                "title": r["title"],
                "filename": r["filename"],
                "filetype": r["filetype"],
                "chapters": json.loads(r["chapters_json"]) if r["chapters_json"] else [],
                "wordCount": r["word_count"],
                "indexingStatus": r["indexing_status"] if "indexing_status" in keys else "ready",
                "chunkCount": r["chunk_count"] if "chunk_count" in keys else 0,
                "createdAt": r["created_at"]
            })
        conn.close()
        return docs

    def get_document(self, doc_id: str, user_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        conn = get_connection()
        cursor = conn.cursor()
        if user_id:
            cursor.execute("SELECT * FROM documents WHERE id = ? AND (user_id = ? OR user_id = 'system')", (doc_id, user_id))
        else:
            cursor.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
        r = cursor.fetchone()
        conn.close()
        if not r:
            return None
        keys = r.keys()
        return {
            "id": r["id"],
            "userId": r["user_id"],
            "title": r["title"],
            "filename": r["filename"],
            "filetype": r["filetype"],
            "extractedText": r["extracted_text"],
            "chapters": json.loads(r["chapters_json"]) if r["chapters_json"] else [],
            "wordCount": r["word_count"],
            "indexingStatus": r["indexing_status"] if "indexing_status" in keys else "ready",
            "chunkCount": r["chunk_count"] if "chunk_count" in keys else 0,
            "createdAt": r["created_at"]
        }

    def search_grounding(self, doc_id: str, query: str, user_id: Optional[str] = None) -> str:
        """Uses Hybrid Vector RAG retrieval over indexed chunks, with safe fallback to authorized extractedText."""
        doc = self.get_document(doc_id, user_id=user_id)
        if not doc or not doc.get("extractedText"):
            return ""

        try:
            from backend.services.rag_service import rag_service
            rag_res = rag_service.retrieve(
                query=query,
                user_id=user_id or doc["userId"],
                document_id=doc_id,
                top_k=5,
                include_system=True
            )
            if rag_res.get("hasRelevantContent") and rag_res.get("contextText"):
                return rag_res["contextText"][:5000]
        except Exception as e:
            print(f"RAG retrieval fallback in search_grounding: {e}")

        return doc["extractedText"][:4000]


document_service = DocumentService()
