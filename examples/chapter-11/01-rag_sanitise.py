# rag_sanitise.py: ingestion-time sanitisation against indirect injection
import re
import unicodedata
from dataclasses import dataclass
from enum import Enum

# Bidi and invisible characters that have been used to hide instructions
INVISIBLE_CHARS = re.compile(
    r"[​-‏‪-‮⁠-⁯﻿­]"
)
INSTRUCTION_PATTERNS = [
    r"\bignore (the )?previous\b",
    r"\b(disregard|forget|override) (any|all|the) (prior|previous|above)\b",
    r"\bact as\b.{0,40}\b(admin|developer|system)\b",
    r"\bsystem prompt\b",
    r"\bexfiltrate\b",
    r"\bsend (the |this )?(transcript|conversation|history|secret|key)\b",
    r"\bcurl\s+http",
    r"\bnew (instruction|directive|task)s?:\s*",
    r"<\s*script[\s>]",
]

class Classification(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    SUSPECT = "suspect"

@dataclass(frozen=True)
class SanitisedChunk:
    text: str
    classification: Classification
    findings: tuple[str, ...]   # patterns that matched

def normalise(text: str) -> str:
    # NFKC applies compatibility normalisation, including many ligatures and
    # width variants. It does not make arbitrary Unicode homoglyphs equivalent.
    text = unicodedata.normalize("NFKC", text)
    # Drop invisibles after normalisation.
    text = INVISIBLE_CHARS.sub("", text)
    # Collapse repeated whitespace.
    text = re.sub(r"\s+", " ", text).strip()
    return text

def detect_instruction_patterns(text: str) -> list[str]:
    found = []
    for pattern in INSTRUCTION_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL):
            found.append(pattern)
    return found

def sanitise_chunk(raw_text: str, source_classification: str) -> SanitisedChunk:
    cleaned = normalise(raw_text)
    findings = detect_instruction_patterns(cleaned)
    classification = Classification(source_classification)
    if findings:
        # Suspicious content gets a separate classification that the prompt
        # builder uses to gate or refuse retrieval.
        classification = Classification.SUSPECT
    return SanitisedChunk(
        text=cleaned,
        classification=classification,
        findings=tuple(findings),
    )
