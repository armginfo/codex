# hybrid_retrieve.py: vector + lexical with permissions filter, then rerank
from dataclasses import dataclass
import asyncio

@dataclass
class Chunk:
    id: str
    text: str
    document_id: str
    classification: str
    score: float

class HybridRetriever:
    def __init__(self, vector_store, lexical_store, reranker, entitlements):
        self.vector = vector_store
        self.lexical = lexical_store
        self.reranker = reranker
        self.entitlements = entitlements

    async def retrieve(
        self,
        *,
        query: str,
        user_id: str,
        top_k: int = 8,
        candidate_k: int = 30,
    ) -> list[Chunk]:
        # 1. Compute the user's entitlement filter ONCE at retrieval time.
        entitlement_filter = await self.entitlements.filter_for(user_id)

        # 2. Run both retrievers in parallel, both with the filter applied
        #    BEFORE ranking - never after.
        vec_task = self.vector.search(
            query=query, k=candidate_k, filter=entitlement_filter
        )
        lex_task = self.lexical.search(
            query=query, k=candidate_k, filter=entitlement_filter
        )
        vec_hits, lex_hits = await asyncio.gather(vec_task, lex_task)

        # 3. Reciprocal rank fusion to merge candidate sets.
        fused = self._rrf_merge(vec_hits, lex_hits, k=60)

        # 4. Rerank top candidates with a cross-encoder.
        reranked = await self.reranker.rerank(query=query, candidates=fused[:candidate_k])

        # 5. Diversify across documents.
        return self._diversify(reranked, top_k=top_k)

    @staticmethod
    def _rrf_merge(*hit_lists, k: int) -> list[Chunk]:
        scores: dict[str, float] = {}
        chunk_by_id: dict[str, Chunk] = {}
        for hits in hit_lists:
            for rank, chunk in enumerate(hits, start=1):
                scores[chunk.id] = scores.get(chunk.id, 0.0) + 1.0 / (k + rank)
                chunk_by_id[chunk.id] = chunk
        return [
            chunk_by_id[chunk_id]
            for chunk_id, _ in sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
        ]

    @staticmethod
    def _diversify(
        chunks: list[Chunk],
        *,
        top_k: int,
        min_distinct_docs: int = 3,
    ) -> list[Chunk]:
        if top_k <= 0:
            return []

        target_distinct = min(top_k, max(0, min_distinct_docs))
        selected: list[Chunk] = []
        selected_ids: set[str] = set()
        seen_docs: set[str] = set()

        # First pass: take the highest-ranked chunk from each document.
        for chunk in chunks:
            if len(seen_docs) >= target_distinct:
                break
            if chunk.document_id in seen_docs or chunk.id in selected_ids:
                continue

            selected.append(chunk)
            selected_ids.add(chunk.id)
            seen_docs.add(chunk.document_id)

        # Second pass: fill remaining places in original reranker order.
        for chunk in chunks:
            if len(selected) >= top_k:
                break
            if chunk.id not in selected_ids:
                selected.append(chunk)
                selected_ids.add(chunk.id)

        return selected
