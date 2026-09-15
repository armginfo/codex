# RAG diversity

A standalone selection helper related to the [chapter 12 hybrid retrieval listing](../../examples/chapter-12/01-hybrid_retrieve.py). This adaptation isolates document diversity. It does not implement retrieval, entitlement filtering, rank fusion, or reranking.

## Run the tests

From the repository root, using Python 3.11:

```sh
python3 -B -m unittest discover -s curated-examples/rag_diversity -p 'test_*.py' -v
```

The four tests cover retaining later distinct documents, preserving input order with zero and positive diversity targets, and clamping an impossible target. They use only the standard library.

## Use the helper

[`diversity.py`](diversity.py) defines immutable `Chunk(doc_id, score, text="")` values and `diversify(chunks, *, top_k, min_distinct_docs)`. Supply chunks in the desired ranking order. The helper does not sort by `score`.

Run this from the repository root:

```sh
PYTHONPATH=curated-examples python3 -B -c 'from rag_diversity.diversity import Chunk, diversify; chunks = [Chunk("a", 1.0), Chunk("a", 0.9), Chunk("a", 0.85), Chunk("b", 0.8), Chunk("c", 0.7)]; print([(c.doc_id, c.score) for c in diversify(chunks, top_k=4, min_distinct_docs=3)])'
```

The result is:

```text
[('a', 1.0), ('a', 0.9), ('b', 0.8), ('c', 0.7)]
```

## Selection and ordering

1. Reject negative `top_k` or `min_distinct_docs`. Return an empty list when `top_k` is zero.
2. Clamp the distinct-document target to the minimum of `min_distinct_docs`, `top_k`, and the number of distinct input `doc_id` values.
3. Scan input order and reserve the first chunk from each new document until the target is met.
4. Scan input order again and select previously unselected input positions until the result reaches `top_k` or input is exhausted.
5. Return selected chunks in their original input order, not reservation order.

Diversity can replace a higher-ranked repeated-document chunk with a later distinct-document chunk, but the relative input order of selected chunks is preserved. With a zero diversity target, the result is simply the first `top_k` input chunks. It can return fewer than `top_k` when there are too few input chunks.

Selection tracks input positions, not unique chunk identifiers or text. Repeated values at different positions can be included. Unlike the printed retriever, this adaptation has no separate chunk ID field.

## Limits

Document diversity does not establish document trust or prevent prompt injection. Apply access controls before retrieval and ranking, and review provenance and content handling separately. The helper assumes the caller supplies appropriate document IDs and a ranked input list; it is not a complete RAG security boundary.

See [validation limits](../../docs/validation.md) and [all curated examples](../README.md).
