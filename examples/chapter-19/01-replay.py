# replay.py: best-effort forensic reconstruction from the trace store
import json
from dataclasses import dataclass

@dataclass
class ReplayBundle:
    trace_id: str
    user_message: str
    system_prompt: str             # exact resolved prompt at the time
    history: list[dict]
    retrieved_chunk_ids: list[str] # exact retrieval order
    retrieved_chunks: list[dict]
    tool_calls: list[dict]
    model_version: str
    prompt_version: str
    policy_bundle_version: str
    obo_claims: dict

def assemble_replay(trace_id: str, trace_store, prompt_registry, corpus, policy_store):
    spans = trace_store.fetch_tree(trace_id)
    root = spans.root("agent.turn")
    retrieval_spans = spans.children_of(root, kind="agent.retrieval")

    return ReplayBundle(
        trace_id=trace_id,
        user_message=root.attributes["agent.user_message"],
        system_prompt=root.attributes["agent.resolved_system_prompt"],
        history=json.loads(root.attributes["agent.history"]),
        retrieved_chunk_ids=[s.attributes["retrieval.chunk_id"] for s in retrieval_spans],
        retrieved_chunks=[
            corpus.fetch_chunk(
                chunk_id=s.attributes["retrieval.chunk_id"],
                corpus_version=s.attributes["retrieval.corpus_version"],
            )
            for s in retrieval_spans
        ],
        tool_calls=[
            {
                "name": s.attributes["tool.name"],
                "version": s.attributes["tool.version"],
                "args": json.loads(s.attributes["tool.args"]),
            }
            for s in spans.children_of(root, kind="agent.tool_call")
        ],
        model_version=root.attributes["agent.model_version"],
        prompt_version=root.attributes["agent.prompt_version"],
        policy_bundle_version=root.attributes["policy.bundle_version"],
        obo_claims=json.loads(root.attributes["agent.obo_claims_redacted"]),
    )

def run_replay(bundle: ReplayBundle, sandbox_runtime):
    return sandbox_runtime.run(
        user_message=bundle.user_message,
        system_prompt=bundle.system_prompt,
        history=bundle.history,
        retrieved_chunks=bundle.retrieved_chunks,
        model_version=bundle.model_version,
        policy_bundle_version=bundle.policy_bundle_version,
    )
