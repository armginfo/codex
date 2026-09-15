# Curated examples

These two runnable adaptations accompany *Securing Enterprise AI Agents* by Thomas De Vos. They are separate from the 53 illustrative printed listings under [`examples/`](../examples/).

| Example | Related chapter | Demonstrates |
| --- | --- | --- |
| [Policy generator](policy_generator/README.md) | [7: Securing tool calls](../examples/chapter-07/README.md) | Generating a limited Rego contract predicate from JSON |
| [RAG diversity](rag_diversity/README.md) | [12: Production RAG architecture](../examples/chapter-12/README.md) | Selecting distinct documents before filling remaining result slots |

## Run the Python tests

From the repository root, using Python 3.11 as the reference environment:

```sh
python3 -B -m unittest discover -s curated-examples -p 'test_*.py' -v
```

There are six Python unittest tests, using only the standard library. No model, retrieval backend, service credentials, or external Python package is required. Optional Rego evaluation requires OPA 1.x and is documented with the policy generator.

## Boundaries

These examples isolate small behaviors, not complete systems. The generated predicate is not complete authorization. Document diversity does not enforce retrieval permissions or prevent prompt injection. Read each example's limitations before adapting it.

The [repository validator](../docs/validation.md) also runs the Python tests. It does not fully validate manuscript Python imports or runtime behavior, YAML workflows, Rego, or Cedar. See [getting started](../docs/getting-started.md) for setup and [security reporting](../SECURITY.md) for sensitive findings.
