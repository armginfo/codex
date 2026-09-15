# state_machine_guard.py: refuse actions outside the current state's allow list
from dataclasses import dataclass

@dataclass(frozen=True)
class State:
    name: str
    allowed_tools: frozenset[str]
    allowed_transitions: frozenset[str]   # states reachable from here

class IllegalStateAction(Exception):
    pass

CASE_STATES = {
    "received": State(
        name="received",
        allowed_tools=frozenset({"load_case"}),
        allowed_transitions=frozenset({"loaded"}),
    ),
    "loaded": State(
        name="loaded",
        allowed_tools=frozenset({
            "search_sanctions_list",
            "get_screening_hit_details",
            "get_customer",
        }),
        allowed_transitions=frozenset({"reviewed"}),
    ),
    "reviewed": State(
        name="reviewed",
        allowed_tools=frozenset({
            "create_case_note",
            "escalate_case",
            "release_payment",
        }),
        allowed_transitions=frozenset({"closed", "escalated"}),
    ),
    "closed": State(
        name="closed",
        allowed_tools=frozenset(),
        allowed_transitions=frozenset(),
    ),
    "escalated": State(
        name="escalated",
        allowed_tools=frozenset(),
        allowed_transitions=frozenset(),
    ),
}

def authorise_action(*, state_name: str, tool_name: str) -> None:
    state = CASE_STATES[state_name]
    if tool_name not in state.allowed_tools:
        raise IllegalStateAction(
            f"tool {tool_name} not allowed in state {state_name}"
        )

def authorise_transition(*, from_state: str, to_state: str) -> None:
    state = CASE_STATES[from_state]
    if to_state not in state.allowed_transitions:
        raise IllegalStateAction(
            f"transition {from_state} -> {to_state} not allowed"
        )
