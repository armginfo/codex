# mcp_policy_gateway.py: enforces OPA policy on every JSON-RPC tool call
import json
from datetime import datetime, timezone
from typing import Any

import httpx

OPA_URL = "http://opa:8181/v1/data/agent/tools"

class PolicyDenied(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason

def evaluate(input_doc: dict) -> tuple[bool, str | None]:
    try:
        response = httpx.post(
            OPA_URL,
            json={"input": input_doc},
            timeout=0.05,   # 50ms hard ceiling for hot-path policy eval
        )
        response.raise_for_status()
        envelope = response.json()
    except (httpx.HTTPError, json.JSONDecodeError, ValueError) as exc:
        raise PolicyDenied("policy engine unavailable or malformed") from exc

    result = envelope.get("result") if isinstance(envelope, dict) else None
    if not isinstance(result, dict) or not isinstance(result.get("allow"), bool):
        raise PolicyDenied("policy result undefined or malformed")
    reasons = result.get("deny_reasons", [])
    if not isinstance(reasons, list) or not all(isinstance(item, str) for item in reasons):
        raise PolicyDenied("policy reasons malformed")
    return result["allow"], "; ".join(sorted(reasons)) or None

def enforce_policy_on_jsonrpc(
    *,
    rpc_request: dict,
    claims: dict,
    case_record: dict,
    session_context: dict,
) -> dict:
    if rpc_request.get("method") != "tools/call":
        return rpc_request   # only tool dispatch is gated here

    params = rpc_request.get("params", {})
    if not isinstance(params, dict):
        raise PolicyDenied("malformed tool-call parameters")
    tool = params.get("name")
    args = params.get("arguments", {})
    if not isinstance(tool, str) or not isinstance(args, dict):
        raise PolicyDenied("malformed tool call")

    input_doc = {
        "tool": tool,
        "args": args,
        "user": {
            "id": claims["sub"],
            "role": claims.get("role"),
            "case_authorisations": claims.get("case_authorisations", []),
        },
        "case": case_record,
        "session": session_context,
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
    }

    allowed, reason = evaluate(input_doc)

    if not allowed:
        raise PolicyDenied(reason or "policy denied")

    return rpc_request
