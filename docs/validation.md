# Validation

Run commands from the repository root. Python 3.11 is the reference environment; the curated Python tests use only the standard library.

## Default checks

```sh
python3 scripts/validate.py
python3 -B -m unittest discover -s curated-examples -p 'test_*.py' -v
```

[`scripts/validate.py`](../scripts/validate.py) performs these checks:

- Requires 53 entries and a matching declared listing count in `source-map.json`.
- Checks listing paths, duplicate paths, file presence, and SHA-256 hashes.
- Compares mapped files with files under `examples/`, excluding chapter `README.md` files, and rejects empty listings.
- Parses printed Python listings with `ast.parse` and JSON listings with `json.loads`.
- Checks printed shell listings with `bash -n` if Bash is available. If Bash is absent, this check is skipped.
- Scans mapped listings for selected private-key, GitHub-token, AWS-access-key, and absolute macOS home-path patterns.
- Checks that required repository files exist.
- Runs the curated Python unittest suite. Test output is included on failure, not on success.

The validator exits nonzero on a detected failure. Its success message reports the listing and chapter counts, hashes, and syntax checks. Interpret that message within the scope above, not as validation of every language or integration.

The [GitHub workflow](../.github/workflows/validate.yml) runs the validator and verbose Python tests on pushes, pull requests, and manual dispatch using `python3` on `ubuntu-24.04`. It does not pin the interpreter to Python 3.11 or run OPA. The workflow has read-only repository permissions, a pinned checkout action, and a five-minute job timeout.

## Curated test coverage

The suite contains six Python tests:

| Example | Tests | Covered behavior |
| --- | ---: | --- |
| [Policy generator](../curated-examples/policy_generator/README.md) | 2 | Expected predicate text and rejection of an expression-injection tool name |
| [RAG diversity](../curated-examples/rag_diversity/README.md) | 4 | Retaining later distinct documents, preserving input order with zero and positive diversity targets, and clamping an impossible target |

These are focused regression tests, not exhaustive input validation or security proofs. The policy tests inspect generated text; they do not execute Rego.

## Optional Rego checks

With OPA 1.x installed, follow the [policy generator commands](../curated-examples/policy_generator/README.md#optional-rego-validation) to generate a policy, run `opa check`, and execute the three supplied Rego tests. Those tests cover a known tool and state, an unknown tool, and an unknown state. They are separate from the six Python tests and the default validator.

## What is not validated

There is no full runtime validation of manuscript Python imports or integrations, YAML workflows, Rego, or Cedar. Python parsing does not resolve dependencies or call services. JSON parsing does not validate an application schema. YAML, Rego, and Cedar printed listings receive integrity and text checks, not runtime checks. Shell syntax checks do not execute commands.

The validator does not test a deployed agent, authorization boundary, model behavior, cloud configuration, or production workflow. Its pattern scan covers only selected patterns in mapped listings, not all files or all possible secrets. It is not a complete check for manuscript files, publishing production artifacts, or private repository links. Review public changes manually as well.

If a listing hash fails, investigate the difference against `source-map.json`. Do not overwrite hashes or modify printed listings just to obtain a passing result. Report ordinary discrepancies through [contributing](../CONTRIBUTING.md), or use [security reporting](../SECURITY.md) for sensitive findings.
