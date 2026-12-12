import re
from typing import List, Dict, Any, Optional
from backend.config import RAG_RELEVANCE_THRESHOLD
from backend.database import get_connection
from backend.services.chunking_service import chunking_service
from backend.services.vector_store_service import vector_store_service
from backend.services.translation_service import translation_service


class RAGService:
    """
    Production Hybrid Multilingual RAG Service:
    1. Structure-aware chunking -> Multilingual embeddings -> Persistent FAISS + SQLite.
    2. Hybrid Retrieval: Semantic vector similarity (FAISS cosine) + Keyword/Equation matching.
    3. Cross-lingual support: Kannada/Hindi/Telugu queries retrieve English/regional source chunks.
    4. Reranking & strict user_id / document_id isolation.
    5. Traceable Source Citations (Document Title — Page N — Section Heading).
    """

    def index_document(
        self,
        document_id: str,
        user_id: str,
        pages: List[Dict[str, Any]],
        default_heading: str = "Core Content",
        force_reindex: bool = False
    ) -> Dict[str, Any]:
        chunks = chunking_service.chunk_pages(pages, default_heading=default_heading)
        if not chunks:
            return {"status": "empty", "chunks_indexed": 0}
        return vector_store_service.index_document_chunks(
            document_id=document_id,
            user_id=user_id,
            chunks=chunks,
            force_reindex=force_reindex
        )

    def delete_document_index(self, document_id: str, user_id: str) -> int:
        return vector_store_service.delete_document(document_id, user_id)

    def _expand_query_with_context(self, query: str, lesson_id: Optional[str], user_id: str) -> str:
        """Uses recent conversation turns if the follow-up question is short or ambiguous."""
        if not lesson_id:
            return query
        words = query.strip().split()
        if len(words) > 8 and not any(p in query.lower() for p in ["this", "that", "it", "again", "more", "example"]):
            return query

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT topic FROM lessons WHERE id = ? AND user_id = ?",
            (lesson_id, user_id)
        )
        lesson_row = cursor.fetchone()
        cursor.execute(
            "SELECT text FROM conversations WHERE lesson_id = ? AND user_id = ? ORDER BY created_at DESC LIMIT 2",
            (lesson_id, user_id)
        )
        conv_rows = cursor.fetchall()
        conn.close()

        context_bits = []
        if lesson_row and lesson_row["topic"]:
            context_bits.append(lesson_row["topic"])
        for r in conv_rows:
            if r["text"]:
                context_bits.append(r["text"][:120])

        if context_bits:
            return f"{query} | Context: {' '.join(context_bits)}"
        return query

    def _keyword_search(
        self,
        query: str,
        user_id: str,
        document_id: Optional[str] = None,
        include_system: bool = True,
        limit: int = 12
    ) -> List[Dict[str, Any]]:
        """Exact keyword, technical term, and equation matching over authorized SQLite chunks."""
        conn = get_connection()
        cursor = conn.cursor()
        sql = """
        SELECT c.*, d.title AS document_title
        FROM document_chunks c
        JOIN documents d ON c.document_id = d.id
        WHERE 1=1
        """
        params: List[Any] = []
        if document_id:
            sql += " AND c.document_id = ?"
            params.append(document_id)
        if include_system:
            sql += " AND (c.user_id = ? OR c.user_id = 'system')"
            params.append(user_id)
        else:
            sql += " AND c.user_id = ?"
            params.append(user_id)

        cursor.execute(sql, params)
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return []

        q_tokens = set(re.findall(r'[A-Za-z0-9_+=/-]{2,}', query.lower()))
        # Also include Unicode words (Kannada/Hindi/Telugu)
        q_unicode = set(re.findall(r'\w{2,}', query.lower()))
        all_q_terms = q_tokens.union(q_unicode)

        scored: List[Dict[str, Any]] = []
        for r in rows:
            rec = dict(r)
            c_low = (rec["content"] + " " + (rec.get("section_heading") or "")).lower()
            c_terms = set(re.findall(r'\w{2,}', c_low))
            overlap = len(all_q_terms.intersection(c_terms))
            phrase_boost = 0.25 if query.strip().lower() in c_low else 0.0
            kw_score = min(1.0, (overlap / max(1, len(all_q_terms))) + phrase_boost)
            if kw_score > 0:
                rec["keyword_score"] = kw_score
                scored.append(rec)

        scored.sort(key=lambda x: x["keyword_score"], reverse=True)
        return scored[:limit]

    def retrieve(
        self,
        query: str,
        user_id: str,
        document_id: Optional[str] = None,
        lesson_id: Optional[str] = None,
        language: str = "en",
        top_k: int = 5,
        include_system: bool = False,
        min_threshold: float = RAG_RELEVANCE_THRESHOLD
    ) -> Dict[str, Any]:
        """
        Executes Hybrid Multilingual Retrieval + Reranking:
        - Expands follow-up queries with conversation context.
        - Runs semantic search (FAISS cosine) + keyword search (exact terms/equations).
        - For non-English queries, also runs English-translated keyword matching without altering response language.
        - Fuses & reranks results, removes duplicates, and formats traceable source citations.
        """
        expanded_query = self._expand_query_with_context(query, lesson_id, user_id)

        # 1. Semantic retrieval via multilingual embeddings + FAISS
        sem_hits = vector_store_service.search_semantic(
            query=expanded_query,
            user_id=user_id,
            document_id=document_id,
            top_k=top_k * 3,
            include_system=include_system
        )

        # 2. Keyword retrieval (native + English-translated terms for cross-lingual technical matching)
        kw_query = expanded_query
        if language != "en":
            try:
                kw_query = f"{expanded_query} {translation_service.translate_text(query, 'en')}"
            except Exception:
                pass

        kw_hits = self._keyword_search(
            query=kw_query,
            user_id=user_id,
            document_id=document_id,
            include_system=include_system,
            limit=top_k * 3
        )

        # 3. Hybrid Score Fusion & Deduplication
        merged: Dict[str, Dict[str, Any]] = {}
        for h in sem_hits:
            cid = h["id"]
            merged[cid] = {
                **h,
                "semantic_score": float(h.get("semantic_score", 0.0)),
                "keyword_score": 0.0
            }

        for h in kw_hits:
            cid = h["id"]
            if cid in merged:
                merged[cid]["keyword_score"] = float(h.get("keyword_score", 0.0))
            else:
                merged[cid] = {
                    **h,
                    "semantic_score": 0.0,
                    "keyword_score": float(h.get("keyword_score", 0.0))
                }

        # 4. Reranking with section-heading alignment bonus
        q_lower = kw_query.lower()
        reranked: List[Dict[str, Any]] = []
        for cid, item in merged.items():
            sem_s = item["semantic_score"]
            kw_s = item["keyword_score"]
            heading = (item.get("section_heading") or "").lower()
            heading_bonus = 0.08 if heading and any(w in heading for w in re.findall(r'\w{3,}', q_lower)) else 0.0
            final_score = round((0.65 * sem_s) + (0.35 * kw_s) + heading_bonus, 4)

            item["score"] = final_score
            reranked.append(item)

        reranked.sort(key=lambda x: x["score"], reverse=True)

        # Apply configurable relevance threshold
        filtered = [r for r in reranked if r["score"] >= min_threshold]

        # If a specific document was explicitly opened (e.g. for generating a lesson/quiz on that doc)
        # and threshold filtered everything out, return its ordered chunks so the document itself is still taught
        if not filtered and document_id and reranked:
            filtered = sorted(reranked, key=lambda x: x.get("chunk_index", 0))[:top_k]

        top_chunks = filtered[:top_k]

        # 5. Format Traceable Source Citations
        citations = []
        seen_cites = set()
        for ch in top_chunks:
            doc_title = ch.get("document_title", "Uploaded Notes")
            pg = ch.get("page_number", 1)
            sec = ch.get("section_heading", "Core Content")
            cite_str = f"{doc_title} — Page {pg} — {sec}"
            if cite_str not in seen_cites:
                seen_cites.add(cite_str)
                citations.append({
                    "chunkId": ch["id"],
                    "documentId": ch["document_id"],
                    "documentTitle": doc_title,
                    "pageNumber": pg,
                    "sectionHeading": sec,
                    "score": ch["score"],
                    "label": cite_str
                })

        combined_context = "\n\n".join([
            f"[Source: {c.get('document_title')} | Page {c.get('page_number')} | Section: {c.get('section_heading')}]\n{c['content']}"
            for c in top_chunks
        ])

        return {
            "query": query,
            "chunks": top_chunks,
            "citations": citations,
            "contextText": combined_context,
            "hasRelevantContent": len(top_chunks) > 0
        }


rag_service = RAGService()
