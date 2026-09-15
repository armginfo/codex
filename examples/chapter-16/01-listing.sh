#!/usr/bin/env bash
# vibe_harden.sh: enforceable skeleton for seven prototype hardening gates
set -euo pipefail
PROTO_DIR="${1:?usage: vibe_harden.sh PROTOTYPE_DIR}"

# Gate 1: caller must run this inside a separately enforced sandbox.
: "${SANDBOX_ASSERTED:?set only after the sandbox policy is active}"
[[ "$SANDBOX_ASSERTED" == "true" ]]
[[ "${NETWORK_EGRESS_POLICY:-}" == "deny" ]]
[[ "${DATA_CLASSIFICATION:-}" == "synthetic" ]]
[[ -z "${PRODUCTION_CREDENTIALS_PRESENT:-}" ]]

# Gate 2: secret scrub (block on findings)
gitleaks detect --source "$PROTO_DIR" --redact --no-banner

# Gate 3: AI-specific SAST and dependency scan
semgrep ci --config p/owasp-top-ten --config p/secrets \
  --config r/python.lang.security --error --quiet "$PROTO_DIR"
SBOM_FILE="$(mktemp "${TMPDIR:-/tmp}/vibe-sbom.XXXXXX.json")"
trap 'rm -f "$SBOM_FILE"' EXIT
syft dir:"$PROTO_DIR" -o cyclonedx-json > "$SBOM_FILE"
grype sbom:"$SBOM_FILE" --fail-on high --quiet

# Gate 5: specification-facing tests, coverage, and mutation score
pytest "$PROTO_DIR/tests" --cov="$PROTO_DIR" --cov-fail-under=70 -q
(
  cd "$PROTO_DIR"
  mutmut run
  mutmut junitxml > mutation-results.xml
)
python - "$PROTO_DIR/mutation-results.xml" <<'PY'
import sys
import xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot()
tests = int(root.attrib.get("tests", 0))
failures = int(root.attrib.get("failures", 0))
errors = int(root.attrib.get("errors", 0))
survived = failures + errors
score = 1.0 if tests == 0 else (tests - survived) / tests
if tests == 0 or score < 0.80:
    raise SystemExit(f"mutation score {score:.1%} below 80% ({tests} mutants)")
PY

# Gate 6: behavioural evals where an agent is involved
if [[ -f "$PROTO_DIR/agent.toml" ]]; then
  python -m eval_runner --suite regression --target "$PROTO_DIR" --fail-under 0.95
fi

# Gates 4 and 7: validate machine-readable evidence and independent approval.
python - "$PROTO_DIR" "${GITHUB_SHA:-local}" <<'PY'
import json
import pathlib
import sys
root = pathlib.Path(sys.argv[1])
commit = sys.argv[2]
threat = json.loads((root / "THREAT_MODEL.json").read_text())
review = json.loads((root / "SECURITY_REVIEW.json").read_text())
required_threat = {"owner", "trust_boundaries", "attack_surfaces", "controls"}
if not required_threat <= threat.keys() or not all(threat[key] for key in required_threat):
    raise SystemExit("threat model lacks required non-empty fields")
if review.get("decision") != "approved" or review.get("commit") != commit:
    raise SystemExit("security review is not an approval for this commit")
if not review.get("reviewer") or review.get("reviewer") == review.get("author"):
    raise SystemExit("security review must identify an independent reviewer")
PY
echo "vibe-harden gates passed"
