# output_filter.py: deterministic egress filter + structured refusal
import re
from dataclasses import dataclass

ACCOUNT_NUMBER = re.compile(r"\b\d{8,}\b")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{1,30}\b")
EMAIL = re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
BEARER_TOKEN = re.compile(r"\b(eyJ[\w-]+\.[\w-]+\.[\w-]+|sk-[\w-]{20,})\b")

class OutputBlocked(Exception):
    pass

@dataclass
class FilteredOutput:
    text: str
    redactions: list[str]

def filter_output(text: str, *, allow_account_numbers: bool = False) -> FilteredOutput:
    redactions = []
    if BEARER_TOKEN.search(text):
        # Tokens leaking is never acceptable. Block, do not just redact.
        raise OutputBlocked("response contains a bearer token")
    if not allow_account_numbers:
        text, n = ACCOUNT_NUMBER.subn("[REDACTED-ACCOUNT]", text)
        if n: redactions.append(f"account_number x{n}")
    text, n = IBAN.subn("[REDACTED-IBAN]", text)
    if n: redactions.append(f"iban x{n}")
    text, n = EMAIL.subn("[REDACTED-EMAIL]", text)
    if n: redactions.append(f"email x{n}")
    return FilteredOutput(text=text, redactions=redactions)

# Structured refusal: a clear shape so callers can react, instead of
# "I cannot help with that" prose that the next-layer code has to parse.
@dataclass(frozen=True)
class Refusal:
    # "policy_denied" | "guard_denied" | "out_of_scope" | "approval_required"
    reason_code: str
    reason_human: str
    next_steps: list[str]    # what the user can do
    correlation_id: str      # ties to the trace span
