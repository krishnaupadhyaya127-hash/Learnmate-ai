import os
import uuid
import numpy as np
import faiss
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from backend.config import FAISS_DIR
from backend.database import get_connection
from backend.services.embedding_service import embedding_service


class VectorStoreService:
    """
    Persistent FAISS Vector Index backed by SQLite metadata.
    - Uses IndexIDMap2(IndexFlatIP(dim)) on L2-normalized vectors for exact cosine similarity.
    - Persists index to disk and reloads across backend restarts.
    - Enforces strict user_id ownership filtering on all retrievals and deletions.
    - Handles model/dimension changes, duplicate prevention, and corruption recovery.
    """

    def __init__(self, index_dir: Path = FAISS_DIR):
        self.index_dir = index_dir
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = self.index_dir / "learnmate.index"
        self._index: Optional[faiss.Index] = None
        self._meta: Optional[Dict[str, Any]] = None
        self._load_or_init()

    def _get_db_meta(self) -> Optional[Dict[str, Any]]:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM rag_index_meta WHERE id = 'primary'")
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def _save_db_meta(self, provider: str, model: str, version: str, dim: int, next_faiss_id: int):
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now(timezone.utc).isoformat()
        cursor.execute("""
        INSERT OR REPLACE INTO rag_index_meta (id, embedding_provider, embedding_model, model_version, vector_dim, next_faiss_id, updated_at)
        VALUES ('primary', ?, ?, ?, ?, ?, ?)
        """, (provider, model, version, dim, next_faiss_id, now))
        conn.commit()
        conn.close()

    def _create_empty_index(self, dim: int) -> faiss.Index:
        base = faiss.IndexFlatIP(dim)
        return faiss.IndexIDMap2(base)

    def _persist_index(self):
        if self._index is not None:
            tmp_path = self.index_dir / "learnmate.index.tmp"
            faiss.write_index(self._index, str(tmp_path))
            os.replace(tmp_path, self.index_path)

    def _load_or_init(self):
        db_meta = self._get_db_meta()
        if db_meta and self.index_path.exists():
            try:
                idx = faiss.read_index(str(self.index_path))
                if idx.d == db_meta["vector_dim"]:
                    self._index = idx
                    self._meta = db_meta
                    return
            except Exception as e:
                print(f"FAISS index load error (will recover from SQLite chunks): {e}")

        # Recovery path: if chunks exist in SQLite but index file is missing/corrupted, rebuild!
        if db_meta:
            self._meta = db_meta
            self._index = self._create_empty_index(db_meta["vector_dim"])
            self._rebuild_from_sqlite()
        else:
            self._index = None
            self._meta = None

    def _rebuild_from_sqlite(self):
        """Rebuilds FAISS index from existing SQLite chunks if index file was missing or corrupted."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, faiss_id, content FROM document_chunks ORDER BY faiss_id ASC")
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            if self._meta:
                self._index = self._create_empty_index(self._meta["vector_dim"])
                self._persist_index()
            return

        texts = [r["content"] for r in rows]
        ids = np.array([int(r["faiss_id"]) for r in rows], dtype=np.int64)
        vecs, emb_meta = embedding_service.embed_documents(texts)

        self._index = self._create_empty_index(emb_meta["vector_dim"])
        self._index.add_with_ids(vecs, ids)
        max_id = int(ids.max()) + 1
        self._save_db_meta(emb_meta["provider"], emb_meta["model"], emb_meta["version"], emb_meta["vector_dim"], max_id)
        self._meta = self._get_db_meta()
        self._persist_index()

    def get_index_info(self) -> Dict[str, Any]:
        self._meta = self._get_db_meta()
        return {
            "initialized": self._index is not None,
            "totalVectors": int(self._index.ntotal) if self._index is not None else 0,
            "meta": self._meta,
            "indexPath": str(self.index_path)
        }

    def index_document_chunks(
        self,
        document_id: str,
        user_id: str,
        chunks: List[Dict[str, Any]],
        force_reindex: bool = False,
        force_local_embeddings: bool = False
    ) -> Dict[str, Any]:
        """
        Embeds and indexes document chunks into persistent FAISS + SQLite.
        Prevents duplicate indexing and automatically re-indexes if embedding model/dim changes.
        """
        if not chunks:
            return {"status": "empty", "chunks_indexed": 0}

        conn = get_connection()
        cursor = conn.cursor()

        # Check existing chunks for duplicate prevention
        cursor.execute("SELECT content_hash, faiss_id FROM document_chunks WHERE document_id = ? AND user_id = ?", (document_id, user_id))
        existing_rows = cursor.fetchall()
        if existing_rows and not force_reindex:
            existing_hashes = {r["content_hash"] for r in existing_rows}
            new_hashes = {c["content_hash"] for c in chunks}
            if existing_hashes == new_hashes:
                conn.close()
                return {"status": "cached", "chunks_indexed": len(existing_rows)}

        # Remove previous vectors for this document if updating/re-indexing
        if existing_rows:
            conn.close()
            self.delete_document(document_id, user_id)
            conn = get_connection()
            cursor = conn.cursor()

        texts = [c["content"] for c in chunks]
        vecs, emb_meta = embedding_service.embed_documents(texts, force_local=force_local_embeddings)
        dim = emb_meta["vector_dim"]

        # Check compatibility with existing FAISS index
        db_meta = self._get_db_meta()
        if db_meta and (db_meta["vector_dim"] != dim or db_meta["embedding_model"] != emb_meta["model"]):
            # Embedding model changed: re-embed all existing chunks so vectors are never mixed!
            conn.close()
            self._reembed_all_existing(emb_meta, force_local=force_local_embeddings)
            conn = get_connection()
            cursor = conn.cursor()
            db_meta = self._get_db_meta()

        if self._index is None or (db_meta and self._index.d != dim):
            self._index = self._create_empty_index(dim)

        next_id = int(db_meta["next_faiss_id"]) if db_meta else 1
        faiss_ids = np.arange(next_id, next_id + len(chunks), dtype=np.int64)

        self._index.add_with_ids(vecs, faiss_ids)

        now = datetime.now(timezone.utc).isoformat()
        for idx, chunk in enumerate(chunks):
            chunk_id = str(uuid.uuid4())
            f_id = int(faiss_ids[idx])
            cursor.execute("""
            INSERT INTO document_chunks (
                id, document_id, user_id, chunk_index, faiss_id, page_number,
                section_heading, content, content_hash, token_count, extraction_method,
                embedding_provider, embedding_model, vector_dim, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                chunk_id,
                document_id,
                user_id,
                chunk["chunk_index"],
                f_id,
                chunk["page_number"],
                chunk["section_heading"],
                chunk["content"],
                chunk["content_hash"],
                chunk["token_count"],
                chunk["extraction_method"],
                emb_meta["provider"],
                emb_meta["model"],
                dim,
                now
            ))

        cursor.execute(
            "UPDATE documents SET indexing_status = 'ready', chunk_count = ? WHERE id = ?",
            (len(chunks), document_id)
        )
        conn.commit()
        conn.close()

        self._save_db_meta(
            emb_meta["provider"],
            emb_meta["model"],
            emb_meta["version"],
            dim,
            next_id + len(chunks)
        )
        self._meta = self._get_db_meta()
        self._persist_index()

        return {
            "status": "indexed",
            "chunks_indexed": len(chunks),
            "provider": emb_meta["provider"],
            "model": emb_meta["model"],
            "vector_dim": dim
        }

    def _reembed_all_existing(self, target_meta: Dict[str, Any], force_local: bool = False):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, content FROM document_chunks ORDER BY faiss_id ASC")
        rows = cursor.fetchall()
        if not rows:
            self._index = self._create_empty_index(target_meta["vector_dim"])
            self._save_db_meta(target_meta["provider"], target_meta["model"], target_meta["version"], target_meta["vector_dim"], 1)
            self._persist_index()
            conn.close()
            return

        texts = [r["content"] for r in rows]
        vecs, emb_meta = embedding_service.embed_documents(texts, force_local=force_local)
        ids = np.arange(1, len(rows) + 1, dtype=np.int64)

        self._index = self._create_empty_index(emb_meta["vector_dim"])
        self._index.add_with_ids(vecs, ids)

        for idx, r in enumerate(rows):
            cursor.execute(
                "UPDATE document_chunks SET faiss_id = ?, embedding_provider = ?, embedding_model = ?, vector_dim = ? WHERE id = ?",
                (int(ids[idx]), emb_meta["provider"], emb_meta["model"], emb_meta["vector_dim"], r["id"])
            )
        conn.commit()
        conn.close()

        self._save_db_meta(emb_meta["provider"], emb_meta["model"], emb_meta["version"], emb_meta["vector_dim"], len(rows) + 1)
        self._persist_index()

    def delete_document(self, document_id: str, user_id: str) -> int:
        """Removes all chunks for a document from both FAISS and SQLite (enforcing user ownership)."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT faiss_id FROM document_chunks WHERE document_id = ? AND user_id = ?", (document_id, user_id))
        rows = cursor.fetchall()
        if not rows:
            conn.close()
            return 0

        ids_to_remove = np.array([int(r["faiss_id"]) for r in rows], dtype=np.int64)
        if self._index is not None and self._index.ntotal > 0:
            try:
                self._index.remove_ids(ids_to_remove)
                self._persist_index()
            except Exception as e:
                print(f"FAISS remove_ids warning: {e}")

        cursor.execute("DELETE FROM document_chunks WHERE document_id = ? AND user_id = ?", (document_id, user_id))
        conn.commit()
        conn.close()
        return len(ids_to_remove)

    def search_semantic(
        self,
        query: str,
        user_id: str,
        document_id: Optional[str] = None,
        top_k: int = 8,
        include_system: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Performs cosine-similarity search in FAISS and strictly filters results
        by authenticated user_id (and optional document_id) via SQLite metadata.
        """
        if self._index is None or self._index.ntotal == 0:
            return []

        db_meta = self._get_db_meta()
        exp_provider = db_meta["embedding_provider"] if db_meta else None
        exp_dim = db_meta["vector_dim"] if db_meta else None

        q_vec, _ = embedding_service.embed_query(query, expected_provider=exp_provider, expected_dim=exp_dim)
        q_mat = q_vec.reshape(1, -1).astype(np.float32)

        # Over-fetch to account for per-user / per-document filtering
        fetch_k = min(int(self._index.ntotal), max(top_k * 6, 30))
        scores, faiss_ids = self._index.search(q_mat, fetch_k)

        candidate_pairs = [
            (int(fid), float(sc))
            for fid, sc in zip(faiss_ids[0], scores[0])
            if int(fid) != -1
        ]
        if not candidate_pairs:
            return []

        id_list = [p[0] for p in candidate_pairs]
        score_map = {p[0]: p[1] for p in candidate_pairs}
        placeholders = ",".join("?" for _ in id_list)

        conn = get_connection()
        cursor = conn.cursor()

        sql = f"""
        SELECT c.*, d.title AS document_title
        FROM document_chunks c
        JOIN documents d ON c.document_id = d.id
        WHERE c.faiss_id IN ({placeholders})
        """
        params: List[Any] = list(id_list)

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

        results = []
        for r in rows:
            rec = dict(r)
            rec["semantic_score"] = max(0.0, score_map.get(rec["faiss_id"], 0.0))
            results.append(rec)

        results.sort(key=lambda x: x["semantic_score"], reverse=True)
        return results[:top_k]


vector_store_service = VectorStoreService()
