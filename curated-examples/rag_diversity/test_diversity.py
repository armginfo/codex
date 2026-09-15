from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from diversity import Chunk, diversify  # noqa: E402


class DiversifyTests(unittest.TestCase):
    def test_late_documents_are_retained(self) -> None:
        chunks = [
            Chunk("doc-a", 1.00),
            Chunk("doc-a", 0.99),
            Chunk("doc-a", 0.98),
            Chunk("doc-a", 0.97),
            Chunk("doc-b", 0.80),
            Chunk("doc-c", 0.70),
        ]
        result = diversify(chunks, top_k=4, min_distinct_docs=3)
        self.assertEqual(4, len(result))
        self.assertEqual({"doc-a", "doc-b", "doc-c"}, {chunk.doc_id for chunk in result})

    def test_preserves_rank_when_diversity_is_zero(self) -> None:
        chunks = [Chunk("a", 1.0), Chunk("a", 0.9), Chunk("b", 0.8)]
        self.assertEqual(chunks[:2], diversify(chunks, top_k=2, min_distinct_docs=0))

    def test_preserves_rank_when_diversity_is_positive(self) -> None:
        chunks = [Chunk("a", 1.0), Chunk("a", 0.9), Chunk("b", 0.8)]
        self.assertEqual(chunks, diversify(chunks, top_k=3, min_distinct_docs=2))

    def test_clamps_impossible_target(self) -> None:
        chunks = [Chunk("a", 1.0), Chunk("b", 0.9)]
        self.assertEqual(chunks, diversify(chunks, top_k=5, min_distinct_docs=9))


if __name__ == "__main__":
    unittest.main()
