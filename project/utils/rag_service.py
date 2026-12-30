"""
PDF RAG (Retrieval-Augmented Generation) Service Module.

Pipeline:
  1. Extract text from uploaded PDF documents using `pypdf`.
  2. Split text into overlapping chunks for accurate retrieval.
  3. Generate embeddings with Gemini (`gemini-embedding-001`) when available.
  4. Store and search chunks in ChromaDB (with automatic in-memory fallback
     using cosine similarity or TF-IDF when ChromaDB or embeddings are offline).
  5. Ground the LLM answer strictly in retrieved context and clearly state
     when the answer is not found in the uploaded document.
"""

from collections import Counter
from dataclasses import dataclass
import hashlib
import math
import re
from typing import Dict, List, Optional, Tuple

from utils.llm_service import GeminiService, GenerationResult

try:
    from pypdf import PdfReader
    PYPDF_AVAILABLE = True
except ImportError:
    PdfReader = None  # type: ignore[assignment]
    PYPDF_AVAILABLE = False

try:
    import chromadb
    CHROMADB_AVAILABLE = True
except ImportError:
    chromadb = None  # type: ignore[assignment]
    CHROMADB_AVAILABLE = False

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how",
    "in", "is", "it", "of", "on", "or", "that", "the", "this", "to", "what",
    "which", "with", "does", "can", "will", "about", "into", "their",
}


@dataclass
class RetrievedChunk:
    """Represents a retrieved text chunk and its similarity score."""

    chunk_id: str
    source: str
    page: int
    text: str
    score: float


def extract_pdf_pages(file_bytes: bytes) -> List[Tuple[int, str]]:
    """Extracts (page_number, text) pairs from raw PDF bytes."""
    if not PYPDF_AVAILABLE:
        raise RuntimeError(
            "PDF processing requires `pypdf`. Run `pip install -r requirements.txt`."
        )
    import io

    reader = PdfReader(io.BytesIO(file_bytes))
    pages: List[Tuple[int, str]] = []
    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append((index, text))
    return pages


def chunk_pages(
    pages: List[Tuple[int, str]],
    source_name: str,
    chunk_size: int = 800,
    chunk_overlap: int = 150,
) -> List[Dict[str, object]]:
    """Splits extracted PDF pages into overlapping text chunks with metadata."""
    if chunk_size <= chunk_overlap:
        chunk_overlap = max(0, chunk_size // 5)

    chunks: List[Dict[str, object]] = []
    step = chunk_size - chunk_overlap

    for page_num, raw_text in pages:
        cleaned = re.sub(r"\s+", " ", raw_text).strip()
        start = 0
        local_idx = 0
        while start < len(cleaned):
            piece = cleaned[start : start + chunk_size].strip()
            if piece:
                digest = hashlib.md5(
                    f"{source_name}:{page_num}:{local_idx}:{piece[:40]}".encode("utf-8")
                ).hexdigest()[:10]
                chunks.append(
                    {
                        "id": f"chunk_{page_num}_{local_idx}_{digest}",
                        "source": source_name,
                        "page": page_num,
                        "text": piece,
                    }
                )
                local_idx += 1
            if start + chunk_size >= len(cleaned):
                break
            start += step

    return chunks


def _tokenize(text: str) -> List[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOP_WORDS and len(w) > 1]


def _cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    if len(vec_a) != len(vec_b) or not vec_a:
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    mag_a = math.sqrt(sum(a * a for a in vec_a))
    mag_b = math.sqrt(sum(b * b for b in vec_b))
    if mag_a == 0.0 or mag_b == 0.0:
        return 0.0
    return dot / (mag_a * mag_b)


class RAGVectorStore:
    """
    Stores PDF chunks and supports similarity retrieval.
    Uses ChromaDB when available with Gemini embeddings, and gracefully falls
    back to in-memory TF-IDF similarity when offline or unconfigured.
    """

    def __init__(self, persist_dir: str = "./chroma_db", collection_name: str = "study_docs") -> None:
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        self.chunks: List[Dict[str, object]] = []
        self.embeddings: List[List[float]] = []
        self.backend_mode: str = "in-memory-tfidf"
        self._collection = None

        if CHROMADB_AVAILABLE:
            try:
                client = chromadb.PersistentClient(path=persist_dir)
                self._collection = client.get_or_create_collection(
                    name=collection_name,
                    metadata={"hnsw:space": "cosine"},
                )
            except Exception:
                self._collection = None

    def clear(self) -> None:
        """Clears stored chunks from memory and ChromaDB."""
        self.chunks.clear()
        self.embeddings.clear()
        self.backend_mode = "in-memory-tfidf"
        if self._collection is not None:
            try:
                existing = self._collection.get()
                ids = existing.get("ids", [])
                if ids:
                    self._collection.delete(ids=ids)
            except Exception:
                pass

    def index_chunks(self, chunks: List[Dict[str, object]], llm: GeminiService) -> str:
        """
        Indexes document chunks using Gemini embeddings + ChromaDB if available,
        otherwise stores them for local TF-IDF retrieval.
        Keeps chunk and embedding lists consistent even across multiple uploads.
        """
        self.chunks.extend(chunks)
        texts = [str(c["text"]) for c in chunks]
        vectors = llm.embed_texts(texts)

        if vectors and len(vectors) == len(chunks):
            # Only append to embeddings if previous chunks also have embeddings
            if len(self.embeddings) == len(self.chunks) - len(chunks):
                self.embeddings.extend(vectors)
                if self._collection is not None:
                    try:
                        self._collection.upsert(
                            ids=[str(c["id"]) for c in chunks],
                            documents=texts,
                            embeddings=vectors,
                            metadatas=[
                                {"source": str(c["source"]), "page": int(c["page"])}
                                for c in chunks
                            ],
                        )
                        self.backend_mode = "chromadb + gemini-embedding-001"
                        return self.backend_mode
                    except Exception:
                        pass
                self.backend_mode = "in-memory + gemini-embedding-001"
                return self.backend_mode

        # Mixed or offline upload: drop partial embeddings so every chunk is searchable via TF-IDF
        self.embeddings.clear()
        self.backend_mode = "in-memory-tfidf (offline fallback)"
        return self.backend_mode

    def retrieve(
        self,
        query: str,
        llm: GeminiService,
        top_k: int = 3,
        min_score: float = 0.08,
    ) -> List[RetrievedChunk]:
        """Retrieves the most relevant chunks for a user question."""
        if not self.chunks:
            return []

        # Attempt semantic search with Gemini embeddings first
        if self.embeddings:
            query_vecs = llm.embed_texts([query])
            if query_vecs:
                q_vec = query_vecs[0]
                if self._collection is not None and "chromadb" in self.backend_mode:
                    try:
                        res = self._collection.query(
                            query_embeddings=[q_vec],
                            n_results=min(top_k, len(self.chunks)),
                        )
                        ids = res.get("ids", [[]])[0]
                        docs = res.get("documents", [[]])[0]
                        metas = res.get("metadatas", [[]])[0]
                        dists = res.get("distances", [[]])[0]
                        found: List[RetrievedChunk] = []
                        for cid, doc, meta, dist in zip(ids, docs, metas, dists):
                            similarity = max(0.0, 1.0 - float(dist))
                            if similarity >= min_score:
                                found.append(
                                    RetrievedChunk(
                                        chunk_id=cid,
                                        source=str(meta.get("source", "Document")),
                                        page=int(meta.get("page", 0)),
                                        text=str(doc),
                                        score=similarity,
                                    )
                                )
                        return found
                    except Exception:
                        pass

                # In-memory cosine fallback using Gemini embeddings
                scored = []
                for chunk, vec in zip(self.chunks, self.embeddings):
                    score = _cosine_similarity(q_vec, vec)
                    if score >= min_score:
                        scored.append(
                            RetrievedChunk(
                                chunk_id=str(chunk["id"]),
                                source=str(chunk["source"]),
                                page=int(chunk["page"]),
                                text=str(chunk["text"]),
                                score=score,
                            )
                        )
                scored.sort(key=lambda item: item.score, reverse=True)
                return scored[:top_k]

        # Pure offline TF-IDF cosine similarity fallback (mirrors Practical 03)
        return self._retrieve_tfidf(query, top_k=top_k, min_score=min_score)

    def _retrieve_tfidf(
        self, query: str, top_k: int = 3, min_score: float = 0.08
    ) -> List[RetrievedChunk]:
        tokenized_docs = [_tokenize(str(c["text"])) for c in self.chunks]
        num_docs = len(tokenized_docs)
        df: Counter = Counter()
        for tokens in tokenized_docs:
            for token in set(tokens):
                df[token] += 1
        idf = {word: math.log((num_docs + 1) / (freq + 1)) + 1.0 for word, freq in df.items()}

        def to_tfidf(tokens: List[str]) -> Dict[str, float]:
            counts = Counter(tokens)
            total = max(1, len(tokens))
            return {w: (cnt / total) * idf.get(w, 1.0) for w, cnt in counts.items()}

        q_vec = to_tfidf(_tokenize(query))
        q_mag = math.sqrt(sum(v * v for v in q_vec.values()))
        if q_mag == 0.0:
            return []

        results: List[RetrievedChunk] = []
        for chunk, tokens in zip(self.chunks, tokenized_docs):
            d_vec = to_tfidf(tokens)
            d_mag = math.sqrt(sum(v * v for v in d_vec.values()))
            if d_mag == 0.0:
                continue
            shared = set(q_vec.keys()) & set(d_vec.keys())
            score = sum(q_vec[t] * d_vec[t] for t in shared) / (q_mag * d_mag)
            if score >= min_score:
                results.append(
                    RetrievedChunk(
                        chunk_id=str(chunk["id"]),
                        source=str(chunk["source"]),
                        page=int(chunk["page"]),
                        text=str(chunk["text"]),
                        score=score,
                    )
                )

        results.sort(key=lambda item: item.score, reverse=True)
        return results[:top_k]


SAMPLE_STUDY_PAGES: List[Tuple[int, str]] = [
    (
        1,
        "Retrieval-Augmented Generation (RAG) improves Large Language Model accuracy "
        "by retrieving relevant passages from external study documents before generating "
        "an answer. The standard pipeline has five steps: document upload, text extraction, "
        "overlapping text chunking, embedding generation, and vector database similarity search.",
    ),
    (
        2,
        "A vector database such as ChromaDB stores numerical embeddings that capture the "
        "semantic meaning of text chunks. Overlapping chunks (for example, 800 characters "
        "with 150-character overlap) help preserve context across sentence boundaries. "
        "When no relevant chunk is retrieved, a trustworthy study assistant states clearly "
        "that the answer is not present in the uploaded document.",
    ),
    (
        3,
        "Prompt engineering techniques include zero-shot prompting, few-shot prompting, "
        "role-based prompting, step-by-step reasoning, and structured output prompting. "
        "Agent memory combines a short-term conversation buffer with long-term student "
        "profile facts such as name, exam goal, learning style, and weak topics.",
    ),
]


def answer_from_document(
    question: str,
    retrieved: List[RetrievedChunk],
    llm: GeminiService,
) -> GenerationResult:
    """
    Answers a question strictly using retrieved document context.
    Explicitly indicates when the document does not contain the answer.
    """
    if not retrieved:
        return GenerationResult(
            text=(
                "The uploaded document does not contain enough relevant information "
                "to answer this question. Try rephrasing your question or uploading "
                "a document that covers this topic."
            ),
            model=llm.model if llm.is_live_ready else "DEMO OUTPUT (retrieval guard)",
            is_mock=not llm.is_live_ready,
            notice=(
                "No matching document chunks passed the similarity threshold."
                if not llm.is_live_ready
                else None
            ),
        )

    context_blocks = [
        f"[Source: {c.source}, Page {c.page}, Score {c.score:.2f}]\n{c.text}"
        for c in retrieved
    ]
    context_text = "\n\n".join(context_blocks)

    system_instruction = (
        "You are a precise Document Q&A assistant. Answer the student's question "
        "USING ONLY the provided document excerpts. "
        "If the answer is not present in the excerpts, respond clearly with: "
        "'This information is not present in the uploaded document.' "
        "Always cite page numbers when referencing information."
    )
    prompt = f"Document Context:\n{context_text}\n\nQuestion: {question}"

    top_chunk = retrieved[0]
    mock_hint = (
        "**[DEMO OUTPUT — Simulated RAG Answer, NOT generated by Gemini]**\n\n"
        f"Most relevant excerpt retrieved from **{top_chunk.source} (Page {top_chunk.page}, "
        f"similarity={top_chunk.score:.2f})**:\n\n> {top_chunk.text}\n\n"
        "In live mode, Gemini synthesizes a direct answer grounded in all retrieved chunks."
    )

    return llm.generate(
        prompt=prompt,
        system_instruction=system_instruction,
        mock_hint=mock_hint,
    )
