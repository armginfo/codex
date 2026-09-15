# orchestrator_dispatch.py: every tool call passes through the guard
def dispatch_tool_call(
    *,
    user_request: str,
    tool: ToolDefinition,
    proposed_args: dict,
    retrieved_summary: str | None,
    obo_token: str,
) -> ToolResult:
    # 1. Policy layer evaluates the deterministic capability check.
    policy_decision = policy_engine.evaluate(
        tool=tool.name,
        args=proposed_args,
        token=obo_token,
    )
    if policy_decision.verdict == "deny":
        return ToolResult.denied(reason=policy_decision.reason)

    # 2. Asymmetric guard runs in parallel for any tool above Tier 1.
    if tool.tier >= 2:
        verdict = guard.check(
            user_request=user_request,
            tool_name=tool.name,
            tool_description=tool.description,
            proposed_args=proposed_args,
            retrieved_content_summary=retrieved_summary,
            tool_tier=tool.tier,
        )
        emit_audit_guard(verdict)
        if verdict.verdict == "deny":
            return ToolResult.denied(reason="guard_deny: " + ",".join(verdict.reasons))
        if verdict.verdict == "review" or policy_decision.verdict == "review":
            return enqueue_for_human_review(tool, proposed_args, verdict, obo_token)

    # 3. Only on allow from both controls do we actually dispatch.
    return tool.invoke(args=proposed_args, token=obo_token)
