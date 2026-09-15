#!/usr/bin/env python3
"""Generate the contract predicate used by the book's Agent Contract example."""

from __future__ import annotations

import json
import re
import sys
from collections.abc import Mapping
from pathlib import Path

IDENTIFIER = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$")


def _identifier(name: str, raw: object) -> str:
    if not isinstance(raw, str) or not IDENTIFIER.fullmatch(raw):
        raise ValueError(f"invalid {name}: {raw!r}")
    return raw


def _states(raw: object) -> list[str]:
    if not isinstance(raw, list) or not raw:
        raise ValueError("allowed_case_states must be a non-empty list")
    return sorted({_identifier("case state", value) for value in raw})


def generate(contract: Mapping[str, object]) -> str:
    raw_tools = contract.get("tools")
    if not isinstance(raw_tools, list) or not raw_tools:
        raise ValueError("tools must be a non-empty list")

    rules: list[str] = []
    seen: set[str] = set()
    for raw_tool in raw_tools:
        if not isinstance(raw_tool, dict):
            raise ValueError("each tool must be an object")
        name = _identifier("tool name", raw_tool.get("name"))
        if name in seen:
            raise ValueError(f"duplicate tool name: {name}")
        seen.add(name)
        states = _states(raw_tool.get("allowed_case_states"))
        states_json = ", ".join(json.dumps(value) for value in states)
        rules.append(
            "contract_allows if {\n"
            f"\tinput.tool == {json.dumps(name)}\n"
            f"\tinput.case.state in {{{states_json}}}\n"
            "}"
        )

    return "package agent.policy\n\n# Generated. Do not edit by hand.\n" + "\n\n".join(rules) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(f"usage: {argv[0]} CONTRACT.json OUTPUT.rego", file=sys.stderr)
        return 2
    source, destination = map(Path, argv[1:])
    contract = json.loads(source.read_text(encoding="utf-8"))
    destination.write_text(generate(contract), encoding="utf-8")
    print(destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
