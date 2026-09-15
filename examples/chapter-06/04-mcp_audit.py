# mcp_audit.py: structured audit emission for every tool call
import json
import logging
import time

audit_log = logging.getLogger("mcp.audit")

def emit_audit(
    *,
    claims: dict,
    tool_name: str,
    tool_version: str,
    args_redacted: dict,
    decision: str,
    reason: str | None,
    latency_ms: int,
) -> None:
    record = {
        "ts": time.time(),
        "user_id": claims.get("sub"),
        "agent_id": (claims.get("act") or {}).get("sub"),
        "agent_version": (claims.get("act") or {}).get("agent_version"),
        "token_jti": claims.get("jti"),
        "tool": tool_name,
        "tool_version": tool_version,
        "args": args_redacted,
        "decision": decision,         # "allow" / "deny" / "approval_required"
        "reason": reason,
        "latency_ms": latency_ms,
    }
    audit_log.info(json.dumps(record, separators=(",", ":")))
