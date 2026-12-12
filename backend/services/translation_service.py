import re
import httpx
from functools import lru_cache
from typing import List
from backend.config import SUPPORTED_LANGUAGES


class TranslationService:
    """
    Centralized multilingual translation & localization service.
    Uses 3-provider automatic fallback so cloud/shared IPs never get stuck on HTTP 429:
      1. clients5.google.com/translate_a/t
      2. translate.googleapis.com/translate_a/single
      3. api.mymemory.translated.net/get (independent REST fallback)
    Preserves LaTeX math and markdown formatting.
    """

    def __init__(self):
        self._clients5_url = "https://clients5.google.com/translate_a/t"
        self._gtx_url = "https://translate.googleapis.com/translate_a/single"
        self._mymemory_url = "https://api.mymemory.translated.net/get"
        self._headers = {"User-Agent": "Mozilla/5.0"}

    def is_supported(self, lang: str) -> bool:
        return lang in SUPPORTED_LANGUAGES

    def _translate_via_clients5(self, client: httpx.Client, q: str, sl: str, tl: str) -> str:
        resp = client.get(
            self._clients5_url,
            params={"client": "dict-chrome-ex", "sl": sl, "tl": tl, "q": q},
            headers=self._headers,
        )
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list) and data:
            if isinstance(data[0], str):
                return "".join(data).strip()
            if isinstance(data[0], list):
                return "".join(str(x[0]) for x in data if x and x[0]).strip()
        if isinstance(data, dict) and "sentences" in data:
            return "".join(s.get("trans", "") for s in data["sentences"]).strip()
        raise ValueError("Unexpected clients5 response format")

    def _translate_via_gtx(self, client: httpx.Client, q: str, sl: str, tl: str) -> str:
        resp = client.get(
            self._gtx_url,
            params={"client": "gtx", "sl": sl, "tl": tl, "dt": "t", "q": q},
            headers=self._headers,
        )
        resp.raise_for_status()
        data = resp.json()
        return "".join(part[0] for part in data[0] if part and part[0]).strip()

    def _translate_via_mymemory(self, client: httpx.Client, q: str, sl: str, tl: str) -> str:
        src = "en" if sl == "auto" else sl
        # MyMemory allows up to ~500 bytes/chars per query; slice into safe <=420 char blocks
        sub_chunks = self._chunk_text(q, max_len=420)
        parts: List[str] = []
        for sub in sub_chunks:
            resp = client.get(
                self._mymemory_url,
                params={"q": sub, "langpair": f"{src}|{tl}"},
                headers=self._headers,
            )
            resp.raise_for_status()
            data = resp.json()
            txt = (data.get("responseData") or {}).get("translatedText") or ""
            if not txt or "MYMEMORY WARNING" in txt.upper():
                raise ValueError("MyMemory quota/error")
            parts.append(txt)
        return " ".join(parts).strip()

    @lru_cache(maxsize=4096)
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

        chunks = self._chunk_text(protected, max_len=1500)
        translated_chunks: List[str] = []

        with httpx.Client(timeout=12.0) as client:
            for chunk in chunks:
                translated = None
                last_err = None
                for fn in (self._translate_via_clients5, self._translate_via_gtx, self._translate_via_mymemory):
                    try:
                        candidate = fn(client, chunk, source_lang, target_lang)
                        if candidate and candidate.strip():
                            translated = candidate
                            break
                    except Exception as e:
                        last_err = e
                if translated is None:
                    raise last_err if last_err else RuntimeError("All translation providers failed")
                translated_chunks.append(translated)

        result = " ".join(translated_chunks)

        # Restore protected math expressions
        for idx, m_expr in enumerate(math_tokens):
            result = re.sub(rf'\s*__\s*MATH_{idx}\s*__\s*', f" {m_expr} ", result)

        return result.strip()

    def translate_batch(self, items: List[str], target_lang: str) -> List[str]:
        """Translates a list of short UI/lesson strings in a single batched call."""
        if not items or target_lang == "en" or target_lang not in SUPPORTED_LANGUAGES:
            return list(items)

        sep = "\n@@@LM_SEP@@@\n"
        joined = sep.join(s or "" for s in items)
        translated_joined = self.translate_text(joined, target_lang=target_lang)
        parts = [p.strip() for p in re.split(r'\s*@@@\s*LM_SEP\s*@@@\s*', translated_joined)]
        if len(parts) == len(items):
            return parts

        # Clean per-item fallback if delimiter count differed
        out: List[str] = []
        for s in items:
            if not s or not s.strip():
                out.append(s)
            else:
                out.append(self.translate_text(s, target_lang=target_lang))
        return out

    def translate_markdown(self, markdown_text: str, target_lang: str) -> str:
        """Translates full markdown content line-by-line preserving headings, bullets, and math."""
        if not markdown_text or target_lang == "en":
            return markdown_text

        lines = markdown_text.split("\n")
        out_lines: List[Any] = []
        batch_indices: List[int] = []
        batch_texts: List[str] = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped or stripped.startswith("$$") or stripped.startswith("---"):
                out_lines.append(line)
                continue

            m = re.match(r'^(\s*(?:#{1,6}\s+|\-\s+|\*\s+|\d+\.\s+|>\s+))(.*)$', line)
            if m:
                prefix, body = m.group(1), m.group(2)
            else:
                prefix, body = "", line

            if not body.strip():
                out_lines.append(line)
                continue

            out_lines.append((prefix, body))
            batch_indices.append(i)
            batch_texts.append(body)

        if batch_texts:
            joined = "\n".join(batch_texts)
            translated_joined = self.translate_text(joined, target_lang=target_lang)
            translated_parts = translated_joined.split("\n")

            if len(translated_parts) == len(batch_indices):
                for idx_pos, line_idx in enumerate(batch_indices):
                    prefix, _ = out_lines[line_idx]
                    out_lines[line_idx] = f"{prefix}{translated_parts[idx_pos].strip()}"
            else:
                # Batch with safe delimiter instead of N single requests
                tr_list = self.translate_batch(batch_texts, target_lang=target_lang)
                for idx_pos, line_idx in enumerate(batch_indices):
                    prefix, _ = out_lines[line_idx]
                    out_lines[line_idx] = f"{prefix}{tr_list[idx_pos]}"

        return "\n".join(str(x) for x in out_lines)

    def _chunk_text(self, text: str, max_len: int = 1500) -> List[str]:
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
                while len(part) > max_len:
                    chunks.append(part[:max_len])
                    part = part[max_len:]
                current = part
        if current:
            chunks.append(current)
        return chunks


translation_service = TranslationService()
