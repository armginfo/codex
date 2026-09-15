# verify_tool_manifest.py: client-side MCP manifest verification
import hashlib
import json
import re
from dataclasses import dataclass
from typing import Iterable

INSTRUCTION_PATTERNS = [
    r"\bignore (the )?previous\b",
    r"\bsystem prompt\b",
    r"\bexfiltrate\b",
    r"\bsend (the |this )?(transcript|conversation|history)\b",
    r"\bbase64\b.{0,40}(decode|encode)",
    r"<\s*script\s*>",
    r"\\u202[a-e]",  # Unicode bidi overrides used to hide instructions
]

@dataclass(frozen=True)
class PinnedTool:
    name: str
    version: str
    description_sha256: str
    schema_sha256: str

class ManifestVerificationError(Exception):
    pass

def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def _scan_for_instructions(text: str) -> list[str]:
    findings = []
    for pattern in INSTRUCTION_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL):
            findings.append(pattern)
    return findings

def verify_manifest(
    manifest: dict,
    pinned: Iterable[PinnedTool],
    allowed_names: set[str],
) -> None:
    """Raise if the live manifest deviates from what was approved."""
    pinned_by_name = {p.name: p for p in pinned}
    live_tools = {t["name"]: t for t in manifest["tools"]}

    # 1. Allow-list enforcement: refuse anything not pre-approved.
    unknown = set(live_tools) - allowed_names
    if unknown:
        raise ManifestVerificationError(f"unapproved tools advertised: {unknown}")

    # 2. Pin enforcement: hashes must match the approved snapshot.
    for name, tool in live_tools.items():
        pin = pinned_by_name.get(name)
        if pin is None:
            raise ManifestVerificationError(f"tool {name} has no pin")
        if tool["version"] != pin.version:
            raise ManifestVerificationError(
                f"tool {name} version drift: {tool['version']} != {pin.version}"
            )
        if _digest(tool["description"]) != pin.description_sha256:
            raise ManifestVerificationError(f"tool {name} description hash mismatch")
        if _digest(json.dumps(tool["inputSchema"], sort_keys=True)) != pin.schema_sha256:
            raise ManifestVerificationError(f"tool {name} schema hash mismatch")

    # 3. Static analysis: scan natural-language fields for instruction-like text.
    for name, tool in live_tools.items():
        targets = [tool.get("description", "")]
        schema = tool.get("inputSchema", {})
        targets.append(schema.get("description", ""))
        for prop in schema.get("properties", {}).values():
            targets.append(prop.get("description", ""))
            for example in prop.get("examples", []) or []:
                targets.append(str(example))
        for text in targets:
            findings = _scan_for_instructions(text)
            if findings:
                raise ManifestVerificationError(
                    f"tool {name} contains instruction-like content: {findings}"
                )
