# Getting started

## Requirements

Use Git and Python 3.11 as the reference environment. The curated examples and their Python tests use only the standard library. No `pip` installation, model account, cloud service, or API key is needed for these tests.

The examples are not an installable application. An optional virtual environment can isolate your experiments, but the documented Python checks do not require one.

## Clone and check

```sh
git clone https://github.com/PacktPublishing/Secure-Agentic-Coding.git
cd Secure-Agentic-Coding
python3 --version
python3 scripts/validate.py
python3 -B -m unittest discover -s curated-examples -p 'test_*.py' -v
```

Check that `python3` selects Python 3.11 for the reference environment. If needed, use `python3.11` in place of `python3` throughout these commands. The separate unittest command shows the six tests individually; the validator also runs them but suppresses their output on success.

## Choose a path

### Read a chapter listing

Use the [chapter index](../README.md#chapter-index) to locate a printed listing. Files under `examples/` illustrate the book's discussion. They may rely on external packages, service interfaces, credentials, or surrounding code that this repository does not supply. Read and adapt them rather than running every file or enabling the example workflows.

### Run a curated adaptation

- [Policy generator](../curated-examples/policy_generator/README.md): convert a small JSON contract into a Rego predicate. Python generation is self-contained; evaluating the Rego requires an optional OPA 1.x installation.
- [RAG diversity](../curated-examples/rag_diversity/README.md): select chunks from an already ranked list, reserving room for distinct documents. No retrieval service or model is involved.

These adaptations are intentionally separate from the printed listings. They are small runnable demonstrations, not full implementations of the chapter architectures.

## Understand the result

Read [validation](validation.md) before interpreting a passing check. The default checks do not fully validate manuscript Python imports or runtime behavior, YAML workflows, Rego, or Cedar. Optional curated Rego checks do not change that boundary.

For ordinary problems, see [contributing](../CONTRIBUTING.md). For suspected vulnerabilities, follow [security reporting](../SECURITY.md) without publishing exploit details.
