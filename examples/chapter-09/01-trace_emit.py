# trace_emit.py: structured tracing for an agent turn
from contextlib import contextmanager
import json
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode

tracer = trace.get_tracer("agent.runtime")

@contextmanager
def span_turn(*, trace_id: str, user_id: str, agent_id: str, agent_version: str,
              task_id: str, model_version: str, prompt_version: str):
    with tracer.start_as_current_span("agent.turn") as span:
        span.set_attributes({
            "agent.trace_id": trace_id,
            "agent.user_id": user_id,
            "agent.agent_id": agent_id,
            "agent.agent_version": agent_version,
            "agent.task_id": task_id,
            "agent.model_version": model_version,
            "agent.prompt_version": prompt_version,
        })
        try:
            yield span
        except Exception as exc:
            span.set_status(Status(StatusCode.ERROR, str(exc)))
            raise

@contextmanager
def span_tool_call(*, tool_name: str, tool_version: str, args_redacted: dict,
                   identity_ref: str):
    with tracer.start_as_current_span("agent.tool_call") as span:
        span.set_attributes({
            "tool.name": tool_name,
            "tool.version": tool_version,
            "tool.identity_ref": identity_ref,    # reference to OBO token, not value
            "tool.args": json.dumps(args_redacted),
        })
        yield span

@contextmanager
def span_retrieval(*, query: str, corpus_version: str):
    with tracer.start_as_current_span("agent.retrieval") as span:
        span.set_attributes({
            "retrieval.query": query[:512],
            "retrieval.corpus_version": corpus_version,
        })
        yield span

@contextmanager
def span_policy(*, rule: str):
    with tracer.start_as_current_span("agent.policy") as span:
        span.set_attribute("policy.rule", rule)
        yield span
