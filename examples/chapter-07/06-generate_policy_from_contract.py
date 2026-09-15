# generate_policy_from_contract.py
import json
import re
import sys
from pathlib import Path

import yaml

PACKAGE_PART = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

def generate_rego(contract_path: Path) -> str:
    contract = yaml.safe_load(contract_path.read_text(encoding="utf-8"))
    package_part = contract["metadata"]["name"].replace("-", "_")
    if not PACKAGE_PART.fullmatch(package_part):
        raise ValueError(
            f"agent name cannot form a Rego package: {package_part!r}"
        )

    rules: list[str] = []
    for tool in contract["tools"]:
        name = tool["name"]
        states = tool["allowed_case_states"]
        if not isinstance(name, str) or not name:
            raise ValueError("each tool must have a non-empty string name")
        if (
            not isinstance(states, list)
            or not states
            or not all(isinstance(state, str) and state for state in states)
        ):
            raise ValueError(
                f"tool {name!r} must have non-empty allowed_case_states"
            )

        state_set = ", ".join(json.dumps(state) for state in states)
        rules.append(
            "contract_tool_state_allowed if {\n"
            f"\tinput.tool == {json.dumps(name)}\n"
            f"\tinput.case.state in {{{state_set}}}\n"
            "}"
        )

    header = (
        f"package agent.contracts.{package_part}\n\n"
        "import future.keywords.if\n"
        "import future.keywords.in\n\n"
        "default contract_tool_state_allowed := false\n\n"
    )
    return header + "\n\n".join(rules) + "\n"

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(
            "usage: generate_policy_from_contract.py CONTRACT.yaml"
        )
    print(generate_rego(Path(sys.argv[1])), end="")
