"""Local TF-IDF embeddings indexed with FAISS for policy evidence retrieval."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

try:
    import faiss
except ImportError:  # Numpy fallback keeps the demo usable before optional FAISS install.
    faiss = None


class RAGEngine:
    """Split policy text by policy ID, embed locally, and retrieve relevant chunks."""

    def __init__(self, policy_path: str | Path) -> None:
        self.policy_path = Path(policy_path)
        self.chunks = self._load_chunks()
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.embeddings = self.vectorizer.fit_transform([chunk["text"] for chunk in self.chunks]).toarray().astype("float32")
        norms = np.linalg.norm(self.embeddings, axis=1, keepdims=True)
        self.embeddings = self.embeddings / np.maximum(norms, 1e-12)
        if faiss is not None:
            self.index = faiss.IndexFlatIP(self.embeddings.shape[1])
            self.index.add(self.embeddings)
        else:
            self.index = None

    def _load_chunks(self) -> list[dict[str, str]]:
        text = self.policy_path.read_text(encoding="utf-8")
        parts = re.split(r"(?=Policy\s+CP\d+\s*:)", text)
        chunks = []
        for part in parts:
            part = part.strip()
            if part:
                match = re.match(r"Policy\s+(CP\d+)", part)
                chunks.append({"policy_id": match.group(1) if match else "GENERAL", "text": part})
        if not chunks:
            raise ValueError(f"No policy documents found in {self.policy_path}")
        return chunks

    def retrieve(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        """Return relevant policy chunks ordered by cosine similarity."""
        if not query.strip():
            return []
        vector = self.vectorizer.transform([query]).toarray().astype("float32")
        norm = np.linalg.norm(vector)
        if norm == 0:
            return []
        vector /= norm
        count = min(max(top_k, 1), len(self.chunks))
        if self.index is not None:
            scores, indices = self.index.search(vector, count)
            results = [(int(idx), float(score)) for idx, score in zip(indices[0], scores[0]) if idx >= 0]
        else:
            scores = (self.embeddings @ vector[0]).tolist()
            results = sorted(enumerate(scores), key=lambda item: item[1], reverse=True)[:count]
        return [
            {**self.chunks[index], "score": round(score, 4)}
            for index, score in results if score > 0
        ]