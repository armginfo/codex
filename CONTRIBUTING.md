# Contributing

Contributions should help readers use the examples from *Securing Enterprise AI Agents* by Thomas De Vos.

## Report a problem

For ordinary documentation or example problems, open an issue with the public file path, Python version, command used, and a minimal, sanitized description of the result. Distinguish printed listings under `examples/` from runnable adaptations under `curated-examples/`.

For suspected vulnerabilities, follow [SECURITY.md](SECURITY.md) instead. Do not include exploit details, secrets, or sensitive logs in public issues or pull requests.

## Propose a change

1. Keep the change focused and explain the reader-facing problem.
2. Preserve printed listings and their provenance. Do not silently rewrite a listing or replace its hash to make validation pass. Report suspected listing errors for maintainer review; keep runnable adaptations separate.
3. For curated behavior changes, add or update focused tests and document the behavior and limitations.
4. Run the checks from the repository root with Python 3.11:

   ```sh
   python3 scripts/validate.py
   python3 -B -m unittest discover -s curated-examples -p 'test_*.py' -v
   ```

5. Include the commands and actual results in the pull request. State any checks you could not run, including optional OPA checks when relevant.

Use relative links for repository files and concise, plain prose. Check links after moving or adding documentation. The [validation guide](docs/validation.md) explains what automated checks do and do not establish.

## Keep public contributions safe

Never add manuscript files, publishing production artifacts, private repository links, credentials, personal data, or real customer records. Use synthetic fixtures. Review both file contents and the proposed diff before submitting. Automated validation is not a complete secret or publication-safety scan.

Preserve the existing [MIT License](LICENSE) and its notices. Submit only material you have the right to share under that license.
