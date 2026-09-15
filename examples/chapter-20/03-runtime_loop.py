# runtime_loop.py: every request passes through the same enforcement chain
async def handle_request(http_request) -> Response:
    # 1. Edge: authn + per-user rate limit
    user = await authn.verify(http_request.headers)
    if not rate_limiter.acquire_for_user(user.id):
        return Response.too_many_requests()

    # 2. Token exchange: mint OBO token for this task
    obo_token = await delegation.exchange_for_obo(
        user_token=user.token,
        target_audience=AGENT_RUNTIME_AUDIENCE,
        scopes=task_scopes_for(http_request),
        task_id=new_task_id(),
    )

    # 3. Orchestrator with budget
    budget = TaskBudget(task_id=obo_token.task_id, **TASK_LIMITS)

    try:
        with span_turn(trace_id=obo_token.task_id, user_id=user.id,
                       agent_id=AGENT_ID, agent_version=AGENT_VERSION,
                       task_id=obo_token.task_id,
                       model_version=MODEL_VERSION,
                       prompt_version=PROMPT_VERSION):
            return await orchestrator.run(
                user_message=http_request.message,
                obo_token=obo_token,
                budget=budget,
            )
    except (BudgetExceeded, LoopDetected) as exc:
        await escalation.queue(reason=str(exc), task_id=obo_token.task_id)
        return Response.degraded(reason="task limit reached")
    except PolicyDenied as exc:
        return Response.refused(reason=exc.reason)
