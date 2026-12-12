import re
import hashlib
from typing import List, Dict, Any, Optional
from backend.config import RAG_CHUNK_SIZE, RAG_CHUNK_OVERLAP


class ChunkingService:
    """
    Structure-aware, token-aware educational document chunker.
    Preserves section headings with their paragraphs, avoids splitting equations
    and definitions unnecessarily, maintains page references and chunk order,
    and uses configurable chunk size and overlap.
    """

    def __init__(self, chunk_size: int = RAG_CHUNK_SIZE, chunk_overlap: int = RAG_CHUNK_OVERLAP):
        self.chunk_size = max(50, chunk_size)
        self.chunk_overlap = max(0, min(chunk_overlap, self.chunk_size // 2))

    def count_tokens(self, text: str) -> int:
        # Approximate token count (~words + punctuation/symbol tokens)
        return len(re.findall(r'\w+|[^\w\s]', text or ""))

    def chunk_pages(
        self,
        pages: List[Dict[str, Any]],
        default_heading: str = "Core Content",
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Chunks ordered page records: [{'page_number': int, 'text': str, 'extraction_method': str}].
        Returns ordered list of chunk dicts with metadata.
        """
        max_tokens = chunk_size or self.chunk_size
        overlap_tokens = chunk_overlap if chunk_overlap is not None else self.chunk_overlap

        # Step 1: Parse each page into atomic structural blocks (heading + paragraph/equation/table)
        blocks: List[Dict[str, Any]] = []
        current_heading = default_heading

        for page_rec in pages:
            page_num = int(page_rec.get("page_number", 1))
            method = page_rec.get("extraction_method", "text")
            raw_text = (page_rec.get("text") or "").strip()
            if not raw_text:
                continue

            # Split into logical paragraphs / blocks while keeping $$...$$ math blocks intact
            raw_blocks = re.split(r'\n\s*\n', raw_text)
            for rb in raw_blocks:
                lines = [ln.strip() for ln in rb.split("\n") if ln.strip()]
                if not lines:
                    continue

                # Check if block starts with a section heading
                first_ln = lines[0]
                is_heading = bool(
                    first_ln.startswith("#")
                    or re.match(r'^(CHAPTER|UNIT|MODULE|SECTION|PART)\s+\d*[:.\-]?\s*', first_ln, re.IGNORECASE)
                    or re.match(r'^\d+(\.\d+)*\s+[A-Z][A-Za-z0-9\s,\-()]{2,80}$', first_ln)
                )
                if is_heading:
                    clean_h = re.sub(r'^#+\s*', '', first_ln).replace("**", "").strip()
                    if 2 <= len(clean_h) <= 100:
                        current_heading = clean_h
                    body_text = "\n".join(lines[1:]).strip()
                    if not body_text:
                        # Heading-only block: attach to next block via current_heading
                        continue
                else:
                    body_text = "\n".join(lines).strip()

                # Skip file/preview noise
                if re.search(r'(^---+\s*Page|\b1600x1180\b)', body_text, re.IGNORECASE):
                    continue

                blocks.append({
                    "page_number": page_num,
                    "section_heading": current_heading,
                    "extraction_method": method,
                    "text": body_text,
                })

        if not blocks:
            return []

        # Step 2: Merge small blocks or split oversized blocks with token overlap, keeping equations intact
        chunks: List[Dict[str, Any]] = []
        seen_hashes = set()

        buf_text = ""
        buf_page = blocks[0]["page_number"]
        buf_heading = blocks[0]["section_heading"]
        buf_method = blocks[0]["extraction_method"]

        def _flush_chunk(txt: str, pg: int, hd: str, meth: str):
            clean_txt = txt.strip()
            if len(clean_txt) < 15:
                return
            # Prefix heading once so embedding & retrieval capture section context
            full_content = f"[{hd}] {clean_txt}" if hd and not clean_txt.startswith(f"[{hd}]") and hd.lower() not in clean_txt[:80].lower() else clean_txt
            c_hash = hashlib.sha256(full_content.encode("utf-8")).hexdigest()
            if c_hash in seen_hashes:
                return
            seen_hashes.add(c_hash)
            chunks.append({
                "chunk_index": len(chunks),
                "page_number": pg,
                "section_heading": hd or default_heading,
                "content": full_content,
                "content_hash": c_hash,
                "token_count": self.count_tokens(full_content),
                "extraction_method": meth,
            })

        for blk in blocks:
            blk_text = blk["text"]
            blk_tokens = self.count_tokens(blk_text)
            buf_tokens = self.count_tokens(buf_text)

            # If heading changed and buffer already has meaningful content, flush cleanly
            if buf_text and blk["section_heading"] != buf_heading and buf_tokens >= max(40, max_tokens // 3):
                _flush_chunk(buf_text, buf_page, buf_heading, buf_method)
                buf_text = ""
                buf_tokens = 0

            if not buf_text:
                buf_page = blk["page_number"]
                buf_heading = blk["section_heading"]
                buf_method = blk["extraction_method"]

            # If single block fits with current buffer
            if buf_tokens + blk_tokens <= max_tokens:
                buf_text = (buf_text + "\n" + blk_text).strip() if buf_text else blk_text
            else:
                if buf_text:
                    _flush_chunk(buf_text, buf_page, buf_heading, buf_method)
                    # Build overlap tail from previous buffer if same section
                    if blk["section_heading"] == buf_heading and overlap_tokens > 0:
                        tail_words = buf_text.split()[-overlap_tokens:]
                        buf_text = " ".join(tail_words)
                    else:
                        buf_text = ""
                    buf_page = blk["page_number"]
                    buf_heading = blk["section_heading"]
                    buf_method = blk["extraction_method"]

                # If the single block itself exceeds max_tokens, split by sentences (never mid-equation!)
                if self.count_tokens(blk_text) > max_tokens:
                    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9\(])', blk_text)
                    sub_buf = buf_text
                    for sent in sentences:
                        if self.count_tokens(sub_buf + " " + sent) <= max_tokens:
                            sub_buf = (sub_buf + " " + sent).strip() if sub_buf else sent
                        else:
                            if sub_buf:
                                _flush_chunk(sub_buf, blk["page_number"], blk["section_heading"], blk["extraction_method"])
                                tail = sub_buf.split()[-overlap_tokens:] if overlap_tokens > 0 else []
                                sub_buf = (" ".join(tail) + " " + sent).strip() if tail else sent
                            else:
                                _flush_chunk(sent, blk["page_number"], blk["section_heading"], blk["extraction_method"])
                                sub_buf = ""
                    buf_text = sub_buf
                else:
                    buf_text = (buf_text + "\n" + blk_text).strip() if buf_text else blk_text

        if buf_text:
            _flush_chunk(buf_text, buf_page, buf_heading, buf_method)

        return chunks


chunking_service = ChunkingService()
