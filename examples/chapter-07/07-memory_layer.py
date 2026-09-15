# memory_layer.py: classified memory writes and policy-aware reads
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import IntEnum
from uuid import uuid4

class TrustLevel(IntEnum):
    USER_DIRECT = 1          # the calling user typed it this turn
    INTERNAL_TOOL = 2        # returned by a Tier 1/2 internal tool
    EXTERNAL_TOOL = 3        # returned by a tool calling outside the perimeter
    USER_UPLOAD = 4          # user-uploaded document content
    RETRIEVED = 5            # corpus chunk
    THIRD_PARTY = 6          # inbound webhook, third-party API content

@dataclass(frozen=True)
class MemoryRecord:
    id: str
    task_id: str
    user_id: str
    written_at: datetime
    trust: TrustLevel
    source_ref: str          # provenance pointer (tool name, doc id, message id)
    content: str
    classification: str      # data classification of the content itself

def write_memory(*, task_id, user_id, trust, source_ref, content, classification):
    return MemoryRecord(
        id=str(uuid4()), task_id=task_id, user_id=user_id,
        written_at=datetime.now(timezone.utc),
        trust=trust, source_ref=source_ref,
        content=content, classification=classification,
    )

# Reads are policy-aware: a record's trust level determines which prompt slot
# it can be read into.
PROMPT_SLOT_MAX_TRUST = {
    "system_instructions": TrustLevel.USER_DIRECT,   # only the user can shape these
    "task_context": TrustLevel.INTERNAL_TOOL,
    "background_data": TrustLevel.RETRIEVED,
    "untrusted_quarantined": TrustLevel.THIRD_PARTY, # fenced, never instructions
}

class MemoryReadDenied(Exception):
    pass

def read_into_slot(record: MemoryRecord, slot: str) -> str:
    max_allowed = PROMPT_SLOT_MAX_TRUST[slot]
    if record.trust > max_allowed:
        raise MemoryReadDenied(
            f"trust {record.trust.name} cannot enter slot {slot} (max {max_allowed.name})"
        )
    return record.content
