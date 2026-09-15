# validate_agent_contract.py: structural and consistency checks
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

CONTRACT_SCHEMA = json.loads(Path("schemas/agent-contract-v1.json").read_text())

class ContractValidationError(Exception):
    pass

def validate_contract(path: Path) -> dict:
    contract = yaml.safe_load(path.read_text())

    # 1. Structural validation against the contract schema.
    Draft202012Validator(CONTRACT_SCHEMA).validate(contract)

    # 2. Tool schemas referenced must exist.
    for tool in contract["tools"]:
        schema_path = Path(tool["schema_ref"])
        if not schema_path.exists():
            raise ContractValidationError(f"missing tool schema: {schema_path}")

    # 3. Tier 3 tools must have approval, sandbox, idempotency, and compensation.
    for tool in contract["tools"]:
        if tool["tier"] >= 3:
            for field in ("approval", "sandbox", "idempotency", "compensation_tool"):
                if field not in tool:
                    raise ContractValidationError(
                        f"tier-3 tool {tool['name']} missing required field: {field}"
                    )

    # 4. Identity must use delegated authority for any tool that touches
    #    user data; the OBO requirement must be on.
    if not contract["identity"].get("obo_required"):
        raise ContractValidationError("obo_required must be true")

    # 5. Constraints must be present and bounded.
    constraints = contract.get("constraints", {})
    for limit in ("max_steps_per_task", "max_total_cost_usd_per_task",
                  "max_wall_clock_seconds_per_task"):
        if limit not in constraints:
            raise ContractValidationError(f"missing required constraint: {limit}")

    return contract

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        try:
            contract = validate_contract(Path(arg))
            print(f"OK: {arg} (agent={contract['metadata']['name']} "
                  f"v{contract['metadata']['version']})")
        except Exception as exc:
            print(f"FAIL: {arg}: {exc}")
            sys.exit(1)
