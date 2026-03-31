"""
Phase 4: Intent-Based Routing (DSPy)
Uses hybrid BM25 and semantic embeddings to route simple queries to a local 8B model,
and complex reasoning tasks to the Qwen3.5-397B core.
"""

from rank_bm25 import BM25Okapi
import numpy as np
# In practice, use sentence-transformers for local fast embedding
# from sentence_transformers import SentenceTransformer

class DSPyRouter:
    def __init__(self):
        # self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        self.complex_keywords = ["architect", "design", "refactor", "analyze", "mathematically", "scale"]
        self.bm25 = BM25Okapi([doc.split(" ") for doc in self.complex_keywords])

    def index_complexity(self, query: str) -> float:
        """
        Hybrid check for complexity. Uses lexical (BM25) approximation here.
        A real implementation merges cosine similarity of semantic embeddings with lexical scores.
        """
        tokens = query.lower().split()
        bm25_scores = self.bm25.get_scores(tokens)
        
        # Mock embedding check for length and structural complexity
        semantic_score = 0.8 if len(tokens) > 20 else 0.2
        lexical_score = max(bm25_scores) if len(bm25_scores) > 0 else 0.0
        
        hybrid_score = (semantic_score * 0.7) + (lexical_score * 0.3)
        return hybrid_score

    def construct_route(self, query: str) -> str:
        """
        Routes based on determined complexity threshold.
        """
        score = self.index_complexity(query)
        if score > 0.5:
            return "Qwen3.5-397B-A17B"
        else:
            return "Llama-3-8B-Local"

if __name__ == "__main__":
    router = DSPyRouter()
    print("Simple task:", router.construct_route("What is the time?"))
    print("Complex task:", router.construct_route("Design a heavily distributed consensus algorithm using raft."))
