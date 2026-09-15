from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from generate_policy import generate  # noqa: E402


class PolicyGeneratorTests(unittest.TestCase):
    def test_generates_valid_namespaced_predicate(self) -> None:
        contract = json.loads((HERE / "agent_contract.json").read_text(encoding="utf-8"))
        policy = generate(contract)
        self.assertIn('input.tool == "search_cases"', policy)
        self.assertIn('input.case.state in {"active", "open", "review"}', policy)
        self.assertNotIn("case.state == '", policy)
        self.assertNotIn("allow if", policy)

    def test_rejects_expression_injection(self) -> None:
        contract = {
            "tools": [
                {
                    "name": 'search_cases"; allow if { true }',
                    "allowed_case_states": ["review"],
                }
            ]
        }
        with self.assertRaises(ValueError):
            generate(contract)


if __name__ == "__main__":
    unittest.main()
