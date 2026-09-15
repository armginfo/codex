# orchestrator_turn.py: one turn, with each layer called by name
def authorise(*, action: str, request, session, obo_token):
    decision = policy_layer.evaluate(
        action=action,
        request=request,
        session=session,
        token=obo_token,
    )
    observability.record_policy_decision(
        action=action,
        request=request,
        decision=decision,
    )
    return decision if decision.verdict == "allow" else None

def run_turn(
    *,
    user_message: str,
    session: Session,
    obo_token: str,
    budget: TaskBudget,
) -> TurnResult:
    # 1. Authorise memory and retrieval before either layer sees the request.
    memory_request = memory_layer.plan_read(
        session=session,
        user_message=user_message,
    )
    if authorise(
        action="memory.read",
        request=memory_request,
        session=session,
        obo_token=obo_token,
    ) is None:
        return TurnResult.denied(reason="memory_read_not_allowed")

    memories = memory_layer.read(memory_request)
    observability.record_memory_read(memory_request, memories)

    retrieval_request = retrieval_layer.plan(
        query=user_message,
        identity=session.user,
        permitted_sources=session.retrieval_sources,
    )
    if authorise(
        action="retrieval.read",
        request=retrieval_request,
        session=session,
        obo_token=obo_token,
    ) is None:
        return TurnResult.denied(reason="retrieval_not_allowed")

    retrieval_result = retrieval_layer.search(
        request=retrieval_request,
        token=obo_token,
    )
    observability.record_retrieval(retrieval_request, retrieval_result)

    prompt = prompt_layer.build(
        system_version=session.system_prompt_version,
        history=memories,
        retrieved=retrieval_result.chunks,
        user_message=user_message,
    )

    # 2. Call the model with cost and step accounting.
    model_response = model_layer.call(
        prompt=prompt, model_version=session.model_version, budget=budget
    )
    observability.record_model_response(model_response)

    # 3. Route any proposed tool call through policy and the contextual guard.
    if model_response.tool_call is not None:
        if authorise(
            action="tool.invoke",
            request=model_response.tool_call,
            session=session,
            obo_token=obo_token,
        ) is None:
            return TurnResult.denied(reason="tool_not_allowed")

        guard_verdict = guard_layer.check(
            user_message=user_message,
            tool_call=model_response.tool_call,
            retrieved=retrieval_result.summary,
        )
        if guard_verdict.verdict != "allow":
            observability.record_guard_decision(guard_verdict)
            return TurnResult.denied(reason="guard_" + guard_verdict.verdict)

        tool_result = tool_layer.invoke(
            call=model_response.tool_call, token=obo_token
        )
        observability.record_tool_result(model_response.tool_call, tool_result)

        memory_write = memory_layer.plan_tool_result_write(
            session=session,
            call=model_response.tool_call,
            result=tool_result,
            origin="tool_result",
        )
        if authorise(
            action="memory.write",
            request=memory_write,
            session=session,
            obo_token=obo_token,
        ) is not None:
            memory_layer.write(memory_write)
            observability.record_memory_write(memory_write)

        return TurnResult.tool_called(tool_result=tool_result)

    # 4. No tool call: deliver the model's natural response.
    return TurnResult.message(text=model_response.text)
