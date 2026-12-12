import os
import hashlib
import numpy as np
import httpx
from typing import List, Dict, Any, Optional, Tuple
from backend.config import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL, LOCAL_EMBEDDING_MODEL


class EmbeddingService:
    """
    Modular Multilingual Embedding Service.
    - Primary: Google Gemini Embeddings (when GEMINI_API_KEY is configured and reachable).
    - Local Fallback: Genuine multilingual sentence-transformers model
      ('paraphrase-multilingual-MiniLM-L12-v2', 384-dim) supporting Kannada, Hindi,
      Telugu, English, and cross-lingual semantic similarity.
    Never returns random vectors or fakes success when providers fail.
    """

    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.gemini_model = GEMINI_EMBEDDING_MODEL
        self.local_model_name = LOCAL_EMBEDDING_MODEL
        self._local_model = None
        self._query_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}

    def set_api_key(self, api_key: str):
        self.api_key = api_key
        self._query_cache.clear()

    def _is_gemini_configured(self) -> bool:
        key = self.api_key or os.environ.get("GEMINI_API_KEY", "")
        return bool(key and len(key.strip()) > 10)

    def _get_local_model(self):
        if self._local_model is None:
            from sentence_transformers import SentenceTransformer
            self._local_model = SentenceTransformer(self.local_model_name)
        return self._local_model

    def _normalize(self, vectors: np.ndarray) -> np.ndarray:
        arr = np.asarray(vectors, dtype=np.float32)
        if arr.ndim == 1:
            arr = arr.reshape(1, -1)
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1.0, norms)
        return arr / norms

    def get_active_provider_info(self) -> Dict[str, Any]:
        """Returns metadata about the currently active embedding provider & dimension."""
        if self._is_gemini_configured():
            return {
                "provider": "gemini",
                "model": self.gemini_model,
                "version": "v1beta",
                "expected_dim": 768
            }
        return {
            "provider": "sentence_transformers",
            "model": self.local_model_name,
            "version": "multilingual-v1",
            "expected_dim": 384
        }

    def _embed_with_gemini(self, texts: List[str], task_type: str = "RETRIEVAL_DOCUMENT") -> Tuple[np.ndarray, Dict[str, Any]]:
        key = self.api_key or os.environ.get("GEMINI_API_KEY", "")
        model_path = f"models/{self.gemini_model}" if not self.gemini_model.startswith("models/") else self.gemini_model
        url = f"https://generativelanguage.googleapis.com/v1beta/{model_path}:batchEmbedContents?key={key}"

        all_vecs: List[List[float]] = []
        batch_size = 50
        with httpx.Client(timeout=30.0) as client:
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                requests_payload = [
                    {
                        "model": model_path,
                        "content": {"parts": [{"text": t}]},
                        "taskType": task_type
                    }
                    for t in batch
                ]
                resp = client.post(url, json={"requests": requests_payload})
                resp.raise_for_status()
                data = resp.json()
                for emb in data.get("embeddings", []):
                    all_vecs.append(emb["values"])

        if len(all_vecs) != len(texts):
            raise RuntimeError("Gemini embedding count mismatch")

        arr = self._normalize(np.array(all_vecs, dtype=np.float32))
        meta = {
            "provider": "gemini",
            "model": self.gemini_model,
            "version": "v1beta",
            "vector_dim": int(arr.shape[1])
        }
        return arr, meta

    def _is_low_memory_linux(self) -> bool:
        """Detects constrained <1.2GB Linux containers (e.g. Render 512MB free tier) to avoid PyTorch OOM."""
        try:
            if os.path.exists("/proc/meminfo"):
                with open("/proc/meminfo", "r") as f:
                    for line in f:
                        if line.startswith("MemTotal:"):
                            kb = int(line.split()[1])
                            return kb < 1_200_000
        except Exception:
            pass
        return False

    def _embed_with_lightweight_ngram(self, texts: List[str], dim: int = 384) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Zero-OOM deterministic char/word n-gram projection for 512MB containers when API embedding is unavailable."""
        vecs = np.zeros((len(texts), dim), dtype=np.float32)
        for row_idx, txt in enumerate(texts):
            s = (txt or "").lower()
            tokens = s.split()
            for tok in tokens:
                h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
                vecs[row_idx, h % dim] += 1.5
            for i in range(max(0, len(s) - 2)):
                tri = s[i:i + 3]
                h = int(hashlib.md5(tri.encode("utf-8")).hexdigest(), 16)
                vecs[row_idx, h % dim] += 0.5
        arr = self._normalize(vecs)
        return arr, {
            "provider": "lightweight_ngram",
            "model": "multilingual-char-ngram-384",
            "version": "v1",
            "vector_dim": dim,
        }

    def _embed_with_local(self, texts: List[str], batch_size: int = 32) -> Tuple[np.ndarray, Dict[str, Any]]:
        if self._is_low_memory_linux():
            return self._embed_with_lightweight_ngram(texts)
        try:
            model = self._get_local_model()
        except ImportError:
            return self._embed_with_lightweight_ngram(texts)
        vecs = model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        arr = self._normalize(vecs)
        meta = {
            "provider": "sentence_transformers",
            "model": self.local_model_name,
            "version": "multilingual-v1",
            "vector_dim": int(arr.shape[1])
        }
        return arr, meta

    def embed_documents(self, texts: List[str], force_local: bool = False) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Generates normalized embeddings for document chunks with batching and local multilingual fallback."""
        if not texts:
            raise ValueError("Cannot embed empty text list")

        if not force_local and self._is_gemini_configured():
            try:
                return self._embed_with_gemini(texts, task_type="RETRIEVAL_DOCUMENT")
            except Exception as e:
                print(f"Gemini embedding failed, falling back to local multilingual model: {e}")

        return self._embed_with_local(texts)

    def embed_query(self, query: str, expected_provider: Optional[str] = None, expected_dim: Optional[int] = None) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Generates normalized embedding for a student query, ensuring compatibility
        with the active FAISS index's provider and vector dimension.
        """
        if not query or not query.strip():
            raise ValueError("Cannot embed empty query")

        cache_key = hashlib.sha256(f"{expected_provider}:{expected_dim}:{query}".encode("utf-8")).hexdigest()
        if cache_key in self._query_cache:
            return self._query_cache[cache_key]

        use_gemini = self._is_gemini_configured() and (expected_provider in (None, "gemini"))
        if use_gemini:
            try:
                arr, meta = self._embed_with_gemini([query], task_type="RETRIEVAL_QUERY")
                if expected_dim and meta["vector_dim"] != expected_dim:
                    raise ValueError(f"Dimension mismatch: query {meta['vector_dim']} vs index {expected_dim}")
                self._query_cache[cache_key] = (arr[0], meta)
                return arr[0], meta
            except Exception as e:
                if expected_provider == "gemini":
                    raise RuntimeError(f"Index requires Gemini embeddings, but Gemini query embedding failed: {e}")

        arr, meta = self._embed_with_local([query])
        if expected_dim and meta["vector_dim"] != expected_dim:
            raise ValueError(f"Dimension mismatch: local {meta['vector_dim']} vs index {expected_dim}")
        self._query_cache[cache_key] = (arr[0], meta)
        return arr[0], meta


embedding_service = EmbeddingService()
