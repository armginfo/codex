from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    doc_id: str
    score: float
    text: str = ""


def diversify(chunks: list[Chunk], *, top_k: int, min_distinct_docs: int) -> list[Chunk]:
    """Preserve ranking while meeting a feasible minimum document count."""
    if top_k < 0 or min_distinct_docs < 0:
        raise ValueError("top_k and min_distinct_docs must be non-negative")
    if top_k == 0:
        return []

    distinct_target = min(min_distinct_docs, top_k, len({chunk.doc_id for chunk in chunks}))
    selected_ids: set[int] = set()
    seen_docs: set[str] = set()

    if distinct_target:
        for index, chunk in enumerate(chunks):
            if chunk.doc_id in seen_docs:
                continue
            selected_ids.add(index)
            seen_docs.add(chunk.doc_id)
            if len(seen_docs) >= distinct_target:
                break

    for index in range(len(chunks)):
        if len(selected_ids) >= top_k:
            break
        if index in selected_ids:
            continue
        selected_ids.add(index)

    return [chunks[index] for index in sorted(selected_ids)]
