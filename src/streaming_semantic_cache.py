#!/usr/bin/env python3
"""
streaming_semantic_cache.py — Event-Driven Streaming & Semantic Vector Caching

WHAT: Provides semantic caching over LLM and OSINT queries. If a query is semantically
similar (> 0.92 cosine similarity) to a cached entry, it returns immediately without calling
the expensive LLM or external API.
INTEGRATION: Uses SQLite vector store (vector_memory_agent.py) + file/memory cache.
"""

import json
import hashlib
import time
import logging
from pathlib import Path
from vector_memory_agent import VectorMemory, embed, cosine, unpack_vector

logger = logging.getLogger("streaming_cache")
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")

class StreamingSemanticCache:
    def __init__(self, threshold=0.92):
        self.threshold = threshold
        self.vm = VectorMemory()
        # ensure table for cache
        self.vm.conn.execute("""
            CREATE TABLE IF NOT EXISTS semantic_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_text TEXT NOT NULL,
                response_text TEXT NOT NULL,
                embedding BLOB,
                created_ts REAL NOT NULL,
                ttl_seconds INTEGER DEFAULT 3600
            )
        """)
        self.vm.conn.commit()

    def get(self, query: str):
        qvec, _ = embed(query)
        now = time.time()
        rows = self.vm.conn.execute(
            "SELECT query_text, response_text, embedding, created_ts, ttl_seconds FROM semantic_cache"
        ).fetchall()

        for q_text, resp, blob, ts, ttl in rows:
            if now - ts > ttl:
                continue # expired
            vec = unpack_vector(blob)
            score = cosine(qvec, vec)
            if score >= self.threshold:
                logger.info(f"[SemanticCache] HIT! Score {score:.3f} for query: '{query}'")
                return {"hit": True, "response": resp, "score": score, "cached_query": q_text}
        return {"hit": False}

    def set(self, query: str, response: str, ttl_seconds=3600):
        qvec, _ = embed(query)
        from vector_memory_agent import pack_vector
        self.vm.conn.execute(
            "INSERT INTO semantic_cache (query_text, response_text, embedding, created_ts, ttl_seconds) VALUES (?,?,?,?,?)",
            (query, response, pack_vector(qvec), time.time(), ttl_seconds)
        )
        self.vm.conn.commit()
        logger.info(f"[SemanticCache] STORED query: '{query}'")

    def stats(self):
        total = self.vm.conn.execute("SELECT COUNT(*) FROM semantic_cache").fetchone()[0]
        return {"cache_entries": total}

    def close(self):
        self.vm.close()

if __name__ == "__main__":
    cache = StreamingSemanticCache(threshold=0.85)
    cache.set("what is esprieaether", "EsprieAether is the autonomous agentic core built by Aether.")
    res = cache.get("tell me about esprieaether")
    print("Cache Result:", res)
    print("Cache Stats:", cache.stats())
    cache.close()
