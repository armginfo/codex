<h1 align="center">Securing Enterprise AI Agents</h1>

<p align="center">This is the code repository for <em>Securing Enterprise AI Agents</em>, published by Packt.</p>

<h2 align="center">A Field Guide to Bounded AI Autonomy, AgentSecOps, and MCP Security</h2>

<p align="center">Thomas De Vos</p>

The repository is named `Secure-Agentic-Coding`.

<details open>
<summary><h2>About the book</h2></summary>

AI agents can read customer data, invoke tools, modify code, and act on behalf of users. Each action raises a practical question: what authority has the agent been given, and what prevents it from exceeding that authority? Prompt review and acceptable-use policies alone cannot control a system that can change production systems.

*Securing Enterprise AI Agents* is a field guide for architects, engineers, security practitioners, and risk teams responsible for putting agents into production. It treats agents as operational actors whose permissions, actions, and failures need explicit controls. You will learn how to assign risk tiers, define trust boundaries, and design a seven-layer enterprise agent architecture with bounded autonomy.

The book examines Model Context Protocol (MCP) security, delegated identity, on-behalf-of authorisation, and tool-call enforcement. It also covers retrieval-augmented generation (RAG) as an attack surface, knowledge governance, and the security boundaries needed for coding agents. Evaluation gates and observability provide evidence of agent behaviour; reliability controls limit cost, loops, and operational impact.

The final chapters connect deployment patterns, policy as code, and incident response through continuous AgentSecOps. A production-readiness checklist helps teams assess whether the controls and evidence justify deployment and who owns that decision. The guidance draws on enterprise engineering and regulated-industry practice, with applications wherever privacy and operational reliability matter.

</details>

<details open>
<summary><h2>Key learnings</h2></summary>

- Distinguish agents from chatbots and copilots by delegated authority and the consequences of their actions.
- Classify agents by risk and match controls to their potential impact.
- Design a seven-layer architecture with explicit trust boundaries and bounded autonomy.
- Secure MCP servers, tool manifests, and the software supply chain.
- Apply least privilege, delegated identity, and on-behalf-of authorisation to agent actions.
- Build tool controls, evaluation gates, and audit traces that support deployment decisions.
- Govern RAG pipelines and enterprise knowledge as security-sensitive systems.
- Establish security boundaries for coding agents and CI/CD workflows.
- Apply policy as code and incident-response procedures within continuous AgentSecOps.
- Conduct a production-readiness review with explicit evidence and decision ownership.

</details>

<details open>
<summary><h2>Chapters</h2></summary>

1. From chatbots to actors
2. The agentic failure modes
3. The enterprise agent operating model
4. Reference architecture for secure agents
5. MCP and the tool-using AI stack
6. Identity for agents
7. Securing tool calls
8. Evals are the new test suite
9. Observability for agents
10. Agent reliability engineering
11. RAG as an attack surface
12. Production RAG architecture
13. Knowledge governance
14. Coding agents in professional teams
15. Security boundaries for AI coding
16. From vibe coding to governed delivery
17. Agent deployment patterns
18. Policy as code for AI agents
19. Incident response for AI systems
20. Continuous AgentSecOps
21. The production readiness checklist

This is the complete chapter list. The [code listing index](#code-listing-index) below covers only chapters with packaged source listings.

</details>

<details open>
<summary><h2>Requirements for this book</h2></summary>

Readers should understand modern application architecture, APIs, cloud services, identity and access management, and the basic purpose of large language models. The book does not require a particular agent framework.

For this companion repository:

- Use Python 3.11 as the reference environment and Git to clone the repository.
- The two curated Python examples and their six tests use the standard library. They do not require package installation, API credentials, or paid services.
- Printed listings are illustrative excerpts. Depending on the listing, you may need additional imports, services, credentials, or integration code to use them in your own environment.
- Optional Rego runtime checks require OPA 1.x. See [getting started](docs/getting-started.md) for instructions.

</details>

<details>
<summary><h2>Get to know the author</h2></summary>

Thomas De Vos is a software engineer and technology leader with extensive experience building and governing systems in financial services. His work connects architecture and software delivery with security and operational risk.

He writes for engineers and technical leaders who need to put AI systems into production while retaining enterprise controls. Outside work, Thomas is a long-distance triathlete and traveller.

</details>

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

## Code listing index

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
