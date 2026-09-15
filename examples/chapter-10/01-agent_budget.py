# agent_budget.py: hard caps applied per task
import time
from dataclasses import dataclass, field
from threading import Lock

class BudgetExceeded(Exception):
    """Raised when an agent run exceeds a configured limit."""

@dataclass
class TaskBudget:
    task_id: str
    max_input_tokens: int = 200_000
    max_output_tokens: int = 50_000
    max_total_cost_usd: float = 5.0
    max_steps: int = 25
    max_wall_clock_seconds: int = 120
    max_tool_calls_per_tool: dict[str, int] = field(default_factory=dict)
    # Internal counters
    _input_tokens: int = 0
    _output_tokens: int = 0
    _cost_usd: float = 0.0
    _steps: int = 0
    _started_at: float = field(default_factory=time.monotonic)
    _tool_call_counts: dict[str, int] = field(default_factory=dict)
    _lock: Lock = field(default_factory=Lock)

    def record_model_call(
        self,
        *,
        input_tokens: int,
        output_tokens: int,
        cost_usd: float,
    ) -> None:
        with self._lock:
            self._input_tokens += input_tokens
            self._output_tokens += output_tokens
            self._cost_usd += cost_usd
            self._check_limits()

    def record_tool_call(self, tool_name: str) -> None:
        with self._lock:
            self._tool_call_counts[tool_name] = self._tool_call_counts.get(tool_name, 0) + 1
            self._check_limits()
            cap = self.max_tool_calls_per_tool.get(tool_name)
            if cap is not None and self._tool_call_counts[tool_name] > cap:
                raise BudgetExceeded(f"per-tool cap exceeded for {tool_name}")

    def record_step(self) -> None:
        with self._lock:
            self._steps += 1
            self._check_limits()

    def _check_limits(self) -> None:
        if self._input_tokens > self.max_input_tokens:
            raise BudgetExceeded(f"input tokens: {self._input_tokens}")
        if self._output_tokens > self.max_output_tokens:
            raise BudgetExceeded(f"output tokens: {self._output_tokens}")
        if self._cost_usd > self.max_total_cost_usd:
            raise BudgetExceeded(f"cost USD: {self._cost_usd:.2f}")
        if self._steps > self.max_steps:
            raise BudgetExceeded(f"steps: {self._steps}")
        if time.monotonic() - self._started_at > self.max_wall_clock_seconds:
            raise BudgetExceeded(
                f"wall clock: {time.monotonic() - self._started_at:.1f}s"
            )
