# Incident-to-gate: <incident ID>

## Incident summary
<one paragraph from the post-mortem>

## Failure class
- [ ] tool misuse
- [ ] data leakage
- [ ] permission escalation
- [ ] prompt injection (direct / indirect)
- [ ] silent workflow corruption
- [ ] cost / DoS
- [ ] audit gap
- [ ] model regression

## Gate added
- [ ] new eval case (path: ___)
- [ ] new policy rule (file: ___)
- [ ] tightened MCP pin (file: ___)
- [ ] new sanitiser pattern (file: ___)
- [ ] new anomaly threshold (metric: ___)
- [ ] runbook section (file: ___)

## Verification
- [ ] gate fails on a synthetic reproduction of the incident
- [ ] gate passes on the fixed configuration
- [ ] gate is part of the blocking CI workflow

## Owner: ___
## Due: ___
