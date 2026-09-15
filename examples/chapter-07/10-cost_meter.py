# cost_meter.py: per-task cost attribution wired into the runtime
from collections import defaultdict
from dataclasses import dataclass, field
from threading import Lock

@dataclass
class CostMeter:
    task_id: str
    user_id: str
    agent_id: str
    by_tool: dict[str, float] = field(default_factory=lambda: defaultdict(float))
    by_model: dict[str, float] = field(default_factory=lambda: defaultdict(float))
    total_usd: float = 0.0
    _lock: Lock = field(default_factory=Lock)

    def add_model_call(self, model: str, input_tokens: int, output_tokens: int,
                       price_input_per_1k: float, price_output_per_1k: float) -> None:
        cost = (input_tokens / 1000.0) * price_input_per_1k + \
               (output_tokens / 1000.0) * price_output_per_1k
        with self._lock:
            self.by_model[model] += cost
            self.total_usd += cost

    def add_tool_call(self, tool: str, cost_usd: float) -> None:
        with self._lock:
            self.by_tool[tool] += cost_usd
            self.total_usd += cost_usd

# At task end, the CostMeter is emitted to the trace + to the cost-anomaly
# detector. A z-score above threshold against the per-(user, agent, task-class)
# baseline triggers automatic capability reduction (per section 20.5).
