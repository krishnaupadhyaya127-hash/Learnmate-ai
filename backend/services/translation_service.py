import re
import httpx
from functools import lru_cache
from typing import List, Dict, Any, Tuple
from backend.config import SUPPORTED_LANGUAGES


class TranslationService:
    """
    Centralized multilingual translation & localization service.
    Translates full educational content (headings, explanations, quizzes,
    visualization labels, and Language Bridge entries) into Kannada, Telugu,
    Hindi, or English while preserving LaTeX math and key technical terms.
    """

    def __init__(self):
        self._endpoint = "https://translate.googleapis.com/translate_a/single"

    def is_supported(self, lang: str) -> bool:
        return lang in SUPPORTED_LANGUAGES

    @lru_cache(maxsize=2048)
    def translate_text(self, text: str, target_lang: str, source_lang: str = "auto") -> str:
        if not text or not text.strip() or target_lang == "en":
            return text
        if target_lang not in SUPPORTED_LANGUAGES:
            return text

        # Protect LaTeX math expressions $$...$$ and $...$ from being mangled
        math_tokens: List[str] = []

        def _save_math(match: re.Match) -> str:
            idx = len(math_tokens)
            math_tokens.append(match.group(0))
            return f" __MATH_{idx}__ "

        protected = re.sub(r'\$\$[\s\S]*?\$\$|\$[^\$]+\$', _save_math, text)

        # Chunk long text safely under 1800 chars per request
        chunks = self._chunk_text(protected, max_len=1600)
        translated_chunks: List[str] = []

        with httpx.Client(timeout=15.0) as client:
            for chunk in chunks:
                last_err = None
                for _attempt in range(2):
                    try:
                        resp = client.get(
                            self._endpoint,
                            params={
                                "client": "gtx",
                                "sl": source_lang,
                                "tl": target_lang,
                                "dt": "t",
                                "q": chunk,
                            },
                        )
                        resp.raise_for_status()
                        data = resp.json()
                        translated = "".join(part[0] for part in data[0] if part and part[0])
                        translated_chunks.append(translated)
                        last_err = None
                        break
                    except Exception as e:
                        last_err = e
                if last_err is not None:
                    raise last_err

        result = " ".join(translated_chunks)

        # Restore protected math expressions
        for idx, m_expr in enumerate(math_tokens):
            result = re.sub(rf'\s*__\s*MATH_{idx}\s*__\s*', f" {m_expr} ", result)

        return result.strip()

    def translate_markdown(self, markdown_text: str, target_lang: str) -> str:
        """Translates full markdown content line-by-line/block-by-block preserving formatting."""
        if not markdown_text or target_lang == "en":
            return markdown_text

        lines = markdown_text.split("\n")
        out_lines: List[str] = []
        batch_indices: List[int] = []
        batch_texts: List[str] = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped or stripped.startswith("$$") or stripped.startswith("---"):
                out_lines.append(line)
                continue

            # Preserve leading markdown prefix (### , - , 1. , > )
            m = re.match(r'^(\s*(?:#{1,6}\s+|\-\s+|\*\s+|\d+\.\s+|>\s+))(.*)$', line)
            if m:
                prefix, body = m.group(1), m.group(2)
            else:
                prefix, body = "", line

            if not body.strip():
                out_lines.append(line)
                continue

            out_lines.append((prefix, body))  # placeholder tuple
            batch_indices.append(i)
            batch_texts.append(body)

        # Translate in combined newline-delimited batches for speed & consistency
        if batch_texts:
            joined = "\n".join(batch_texts)
            translated_joined = self.translate_text(joined, target_lang=target_lang)
            translated_parts = translated_joined.split("\n")

            # If line count matches, map 1-to-1; otherwise translate individually
            if len(translated_parts) == len(batch_indices):
                for idx_pos, line_idx in enumerate(batch_indices):
                    prefix, _ = out_lines[line_idx]  # type: ignore
                    out_lines[line_idx] = f"{prefix}{translated_parts[idx_pos].strip()}"
            else:
                for line_idx in batch_indices:
                    prefix, body = out_lines[line_idx]  # type: ignore
                    tr_body = self.translate_text(body, target_lang=target_lang)
                    out_lines[line_idx] = f"{prefix}{tr_body}"

        return "\n".join(out_lines)

    def _chunk_text(self, text: str, max_len: int = 1600) -> List[str]:
        if len(text) <= max_len:
            return [text]
        chunks: List[str] = []
        current = ""
        for part in text.split("\n"):
            if len(current) + len(part) + 1 <= max_len:
                current = (current + "\n" + part).strip() if current else part
            else:
                if current:
                    chunks.append(current)
                current = part[:max_len]
        if current:
            chunks.append(current)
        return chunks


translation_service = TranslationService()
