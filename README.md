# Securing Enterprise AI Agents

Reader companion for *Securing Enterprise AI Agents* by Thomas De Vos, published by Packt. The repository is named `Secure-Agentic-Coding`.

## What is included

- [`examples/`](examples/): 53 printed listings across 15 chapters. These are illustrative source material, not a deployable application. Imports, services, credentials, and integration code may need to be supplied separately.
- [`curated-examples/`](curated-examples/README.md): two small, runnable adaptations with six Python `unittest` tests. They demonstrate policy generation and document diversity without external Python dependencies.
- [`source-map.json`](source-map.json): listing paths, chapter titles, and SHA-256 hashes for checking listing integrity.

The book provides the surrounding explanations. This public repository must not contain manuscript files, publishing production artifacts, or private repository links.

## Get started

Use Python 3.11 as the reference environment. Git and Python are sufficient for the curated Python tests; no package installation or API credentials are needed.

```sh
git clone https://github.com/PacktPublishing/Secure-Agentic-Coding.git
cd Secure-Agentic-Coding
python3 --version
python3 scripts/validate.py
python3 -B -m unittest discover -s curated-examples -p 'test_*.py' -v
```

See [getting started](docs/getting-started.md) for individual examples and [validation](docs/validation.md) for the exact checks and limitations. Rego runtime checks are optional and require OPA 1.x.

Validation checks integrity, selected syntax, and the curated Python tests. It does not fully validate manuscript Python imports or runtime behavior, YAML workflows, Rego, or Cedar. Passing checks do not establish production readiness or complete authorization enforcement.

## Chapter index

This index follows `source-map.json` and includes only chapters with packaged listings. Each chapter directory lists its files.

| Chapter | Topic | Listings |
| --- | --- | ---: |
| [4](examples/chapter-04/README.md) | Reference architecture for secure agents | 1 |
| [5](examples/chapter-05/README.md) | MCP and the tool-using AI stack | 3 |
| [6](examples/chapter-06/README.md) | Identity for agents | 4 |
| [7](examples/chapter-07/README.md) | Securing tool calls | 12 |
| [8](examples/chapter-08/README.md) | Evals are the new test suite | 3 |
| [9](examples/chapter-09/README.md) | Observability for agents | 1 |
| [10](examples/chapter-10/README.md) | Agent reliability engineering | 3 |
| [11](examples/chapter-11/README.md) | RAG as an attack surface | 2 |
| [12](examples/chapter-12/README.md) | Production RAG architecture | 1 |
| [14](examples/chapter-14/README.md) | Coding agents in professional teams | 1 |
| [15](examples/chapter-15/README.md) | Security boundaries for AI coding | 5 |
| [16](examples/chapter-16/README.md) | From vibe coding to governed delivery | 2 |
| [18](examples/chapter-18/README.md) | Policy as code for AI agents | 7 |
| [19](examples/chapter-19/README.md) | Incident response for AI systems | 1 |
| [20](examples/chapter-20/README.md) | Continuous AgentSecOps | 7 |
| **Total** | **15 chapters** | **53** |

## Contributing and security

Read [contributing](CONTRIBUTING.md) before proposing changes. For suspected vulnerabilities, follow [security reporting](SECURITY.md) and do not publish exploit details in an issue or pull request.

## License

This repository uses Packt's existing [MIT License](LICENSE). Keep its copyright and permission notice when copying or distributing covered material.
