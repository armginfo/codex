#!/usr/bin/env python3
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP_PATH = ROOT / "source-map.json"
errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


try:
    payload = json.loads(MAP_PATH.read_text(encoding="utf-8"))
except (FileNotFoundError, json.JSONDecodeError) as exc:
    print(f"ERROR: invalid or missing source-map.json: {exc}")
    sys.exit(1)

listings = payload.get("listings", [])
if payload.get("listing_count") != 53 or len(listings) != 53:
    fail("expected 53 listings in source-map.json")

expected: set[str] = set()
for item in listings:
    rel = item.get("file", "")
    if not isinstance(rel, str) or not rel.startswith("examples/"):
        fail(f"invalid listing path: {rel!r}")
        continue
    path = (ROOT / rel).resolve()
    try:
        path.relative_to(ROOT.resolve())
    except ValueError:
        fail(f"listing escapes repository root: {rel}")
        continue
    if rel in expected:
        fail(f"duplicate listing path: {rel}")
    expected.add(rel)
    if not path.is_file():
        fail(f"missing listing: {rel}")
        continue
    if digest(path) != item.get("sha256"):
        fail(f"hash mismatch: {rel}")

actual = {
    path.relative_to(ROOT).as_posix()
    for path in (ROOT / "examples").rglob("*")
    if path.is_file() and path.name != "README.md"
}
if actual != expected:
    for rel in sorted(expected - actual):
        fail(f"missing generated file: {rel}")
    for rel in sorted(actual - expected):
        fail(f"unmapped generated file: {rel}")

for rel in sorted(expected):
    path = ROOT / rel
    if not path.is_file():
        continue  # Missing files were reported during inventory validation.
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        fail(f"empty listing: {rel}")
        continue
    if path.suffix == ".py":
        try:
            ast.parse(text, filename=rel)
        except SyntaxError as exc:
            fail(f"Python syntax error in {rel}: {exc}")
    elif path.suffix == ".json":
        try:
            json.loads(text)
        except json.JSONDecodeError as exc:
            fail(f"JSON syntax error in {rel}: {exc}")

    patterns = {
        "private key": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        "GitHub token": r"gh[pousr]_[A-Za-z0-9]{20,}",
        "AWS access key": r"AKIA[0-9A-Z]{16}",
        "absolute macOS home path": re.escape("/" + "Users" + "/") + r"[^/\s]+/",
    }
    for label, pattern in patterns.items():
        if re.search(pattern, text):
            fail(f"possible {label} in {rel}")

bash = shutil.which("bash")
if bash:
    for path in sorted((ROOT / "examples").rglob("*.sh")):
        result = subprocess.run([bash, "-n", str(path)], capture_output=True, text=True)
        if result.returncode:
            fail(f"Bash syntax error in {path.relative_to(ROOT)}: {result.stderr.strip()}")

required = [
    "README.md",
    "MATERIALS-MANIFEST.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "LICENSE",
    ".gitignore",
    ".github/workflows/validate.yml",
]
for rel in required:
    if not (ROOT / rel).is_file():
        fail(f"missing repository file: {rel}")

curated_tests = subprocess.run(
    [sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "curated-examples"), "-p", "test_*.py"],
    cwd=ROOT,
    capture_output=True,
    text=True,
    env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
)
if curated_tests.returncode:
    fail(f"curated example tests failed: {curated_tests.stdout}{curated_tests.stderr}")

if errors:
    print("\n".join(f"ERROR: {message}" for message in errors))
    sys.exit(1)

chapter_count = len({item["chapter"] for item in listings})
print(f"PASS: {len(listings)} listings across {chapter_count} chapters; hashes and syntax valid")
