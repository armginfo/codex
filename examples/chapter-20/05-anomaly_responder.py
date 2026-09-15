# anomaly_responder.py: auto-quarantine on defined signals
class AnomalyResponder:
    def __init__(self, capability_store, corpus, identity_provider, prompt_registry, pager):
        self.capabilities = capability_store
        self.corpus = corpus
        self.identity = identity_provider
        self.prompts = prompt_registry
        self.pager = pager

    async def on_signal(self, signal: Signal) -> None:
        action_taken = None

        if signal.kind == "cost_spike_user":
            await self.capabilities.reduce_for_user(
                user_id=signal.user_id, drop_tiers={3}, reason=signal.summary
            )
            action_taken = "cap reduced for user"

        elif signal.kind == "secret_in_trace":
            await self.identity.revoke_token(token_ref=signal.token_ref)
            action_taken = "token revoked"

        elif signal.kind == "corpus_injection_detected":
            await self.corpus.quarantine_document(
                document_id=signal.document_id, reason=signal.summary
            )
            action_taken = "document quarantined"

        elif signal.kind == "drift_below_baseline":
            current = await self.prompts.current_version(agent=signal.agent_id)
            last_good = await self.prompts.last_above_threshold(
                agent=signal.agent_id, threshold=signal.baseline
            )
            if current != last_good:
                await self.prompts.rollback(agent=signal.agent_id, to=last_good)
                action_taken = f"prompt rolled back to {last_good}"

        # Always page a human, even if the action was automated.
        await self.pager.page(
            severity=signal.severity,
            summary=signal.summary,
            action_taken=action_taken,
        )
