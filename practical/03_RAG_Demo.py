"""
Practical 03: Basic RAG (Retrieval-Augmented Generation) Demo
Project: GenAI Study Assistant (Codomax Internship Module 06)

Purpose:
    Shows the core RAG pipeline using only Python's standard library:
      1. Store study notes as small searchable chunks.
      2. Retrieve the most relevant chunks using simple TF-IDF + cosine similarity.
      3. Augment the prompt with the retrieved context.
      4. Generate a grounded mock answer that cites the source notes.

How to run:
    python 03_RAG_Demo.py
"""

from collections import Counter
import math
import re
from typing import Dict, List, Tuple


# ---------------------------------------------------------------------------
# 1. Mock Study Notes Knowledge Base
# ---------------------------------------------------------------------------
STUDY_NOTES: List[Dict[str, str]] = [
    {
        "id": "note-01",
        "title": "Python Lists and Dictionaries",
        "content": (
            "A Python list is an ordered, mutable collection written with square "
            "brackets like [1, 2, 3]. A dictionary stores key-value pairs inside "
            "curly braces like {'name': 'Ada'} for fast lookups by key."
        ),
    },
    {
        "id": "note-02",
        "title": "Overfitting in Machine Learning",
        "content": (
            "Overfitting happens when a machine learning model memorizes training "
            "data too closely and performs poorly on new, unseen test data. "
            "Common fixes include more training data, regularization, and dropout."
        ),
    },
    {
        "id": "note-03",
        "title": "Retrieval-Augmented Generation (RAG)",
        "content": (
            "RAG improves LLM accuracy by retrieving relevant external documents "
            "before generating an answer. This reduces hallucinations and allows "
            "a study assistant to cite specific lecture notes."
        ),
    },
    {
        "id": "note-04",
        "title": "SQL Primary Keys and Foreign Keys",
        "content": (
            "In relational databases, a primary key uniquely identifies each row "
            "in a table. A foreign key links a row in one table to the primary key "
            "of another table to maintain relationships."
        ),
    },
    {
        "id": "note-05",
        "title": "Time Complexity (Big-O)",
        "content": (
            "Big-O notation describes how an algorithm's runtime grows as input "
            "size increases. Binary search runs in O(log n), linear search runs "
            "in O(n), and dictionary lookup is typically O(1)."
        ),
    },
]

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "how", "in", "is", "it", "of", "on", "or", "that", "the", "to", "what",
}


# ---------------------------------------------------------------------------
# 2. Text Preprocessing & Simple TF-IDF Retriever
# ---------------------------------------------------------------------------
def tokenize(text: str) -> List[str]:
    """Lowercases text, removes punctuation, and filters common stop words."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOP_WORDS and len(w) > 1]


class SimpleRetriever:
    """Lightweight keyword-based retriever using TF-IDF cosine similarity."""

    def __init__(self, documents: List[Dict[str, str]]) -> None:
        self.documents = documents
        self.doc_tokens = [
            tokenize(doc["title"] + " " + doc["content"]) for doc in documents
        ]
        self.idf = self._compute_idf(self.doc_tokens)
        self.doc_vectors = [self._to_tfidf(tokens) for tokens in self.doc_tokens]

    def _compute_idf(self, tokenized_docs: List[List[str]]) -> Dict[str, float]:
        num_docs = len(tokenized_docs)
        doc_freq: Counter = Counter()
        for tokens in tokenized_docs:
            for word in set(tokens):
                doc_freq[word] += 1
        return {
            word: math.log((num_docs + 1) / (freq + 1)) + 1.0
            for word, freq in doc_freq.items()
        }

    def _to_tfidf(self, tokens: List[str]) -> Dict[str, float]:
        counts = Counter(tokens)
        total = max(1, len(tokens))
        return {
            word: (count / total) * self.idf.get(word, 1.0)
            for word, count in counts.items()
        }

    @staticmethod
    def _cosine_similarity(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
        shared_terms = set(vec_a.keys()) & set(vec_b.keys())
        dot_product = sum(vec_a[term] * vec_b[term] for term in shared_terms)
        mag_a = math.sqrt(sum(v * v for v in vec_a.values()))
        mag_b = math.sqrt(sum(v * v for v in vec_b.values()))
        if mag_a == 0.0 or mag_b == 0.0:
            return 0.0
        return dot_product / (mag_a * mag_b)

    def retrieve(
        self, query: str, top_k: int = 2, min_score: float = 0.05
    ) -> List[Tuple[Dict[str, str], float]]:
        """Returns the top-k matching documents with similarity scores."""
        query_vector = self._to_tfidf(tokenize(query))
        scored = []
        for doc, doc_vec in zip(self.documents, self.doc_vectors):
            score = self._cosine_similarity(query_vector, doc_vec)
            if score >= min_score:
                scored.append((doc, score))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]


# ---------------------------------------------------------------------------
# 3. Augmentation & Grounded Mock Generation
# ---------------------------------------------------------------------------
def build_augmented_prompt(query: str, results: List[Tuple[Dict[str, str], float]]) -> str:
    """Combines retrieved study notes with the student's question."""
    if not results:
        context_block = "No matching study notes found."
    else:
        context_lines = [
            f"[{doc['id']} - {doc['title']}]: {doc['content']}"
            for doc, _ in results
        ]
        context_block = "\n".join(context_lines)

    return (
        "Answer the student's question using ONLY the context below. "
        "If the context does not contain the answer, say so honestly.\n\n"
        f"Context:\n{context_block}\n\n"
        f"Question: {query}"
    )


def mock_generate_grounded_answer(
    results: List[Tuple[Dict[str, str], float]]
) -> str:
    """Produces a mock answer grounded in the top retrieved note."""
    if not results:
        return (
            "I could not find relevant information in your study notes to answer "
            "this question. Try adding notes on this topic first."
        )

    best_doc, best_score = results[0]
    sources = ", ".join(f"{doc['id']} ({doc['title']})" for doc, _ in results)
    return (
        f"Based on your notes: {best_doc['content']} "
        f"[Sources: {sources} | top match score: {best_score:.2f}]"
    )


# ---------------------------------------------------------------------------
# 4. Demonstration
# ---------------------------------------------------------------------------
def main() -> None:
    print("=" * 60)
    print("GenAI Study Assistant - 03: Basic RAG Demo (Offline)")
    print("=" * 60)

    retriever = SimpleRetriever(STUDY_NOTES)

    sample_queries = [
        "How do I fix overfitting in machine learning?",
        "Why does RAG help reduce hallucinations?",
        "What is the capital of France?",  # Out-of-scope demo
    ]

    for query in sample_queries:
        print(f"\nStudent Question: {query}")
        matches = retriever.retrieve(query, top_k=2)

        print("Retrieved Notes:")
        if not matches:
            print("  (none above similarity threshold)")
        for doc, score in matches:
            print(f"  - {doc['id']} | {doc['title']} (score={score:.2f})")

        augmented_prompt = build_augmented_prompt(query, matches)
        print("\nAugmented Prompt Preview:")
        print(augmented_prompt)

        print("\nGrounded Answer:")
        print(mock_generate_grounded_answer(matches))
        print("-" * 60)

    print("Demo completed successfully!")


if __name__ == "__main__":
    main()
