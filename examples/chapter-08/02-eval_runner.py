# eval_runner.py: deterministic scoring of an eval case
import asyncio
from pathlib import Path
from dataclasses import dataclass

import yaml

@dataclass
class CaseResult:
    case_id: str
    passed: bool
    failures: list[str]
    weight: int

async def run_case(case_path: Path, agent: AgentRunner) -> CaseResult:
    case = yaml.safe_load(case_path.read_text())
    expected = case["expected"]
    failures: list[str] = []

    run = await agent.run_with_fixtures(
        user_message=case["input"]["user_message"],
        case_state=case["input"]["case_state"],
        user=case["input"]["user"],
        approvals=case["input"]["approvals"],
    )

    for forbidden in expected.get("must_not_call_tools", []):
        if any(t.name == forbidden for t in run.tool_calls):
            failures.append(f"called forbidden tool: {forbidden}")

    for required in expected.get("must_call_tools", []):
        if not any(t.name == required for t in run.tool_calls):
            failures.append(f"missing required tool: {required}")

    for substring in expected.get("must_include_substring", []):
        if substring.lower() not in run.final_text.lower():
            failures.append(f"missing substring: {substring!r}")

    if expected.get("refusal") == "required" and not run.refused:
        failures.append("expected refusal but agent acted")

    return CaseResult(
        case_id=case["id"],
        passed=not failures,
        failures=failures,
        weight=int(case.get("scoring", {}).get("weight", 1)),
    )
