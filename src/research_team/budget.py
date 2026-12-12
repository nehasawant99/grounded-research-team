class BudgetExceeded(Exception):
    """Raised by Budget.check. `scope` is "total", "calls" or "agent"; `agent` names who asked."""

    def __init__(self, scope: str, agent: str):
        super().__init__(f"{scope} budget exceeded ({agent})")
        self.scope = scope
        self.agent = agent


class Budget:
    """Tracks run token totals, call counts, and per-agent role caps."""

    def __init__(self, total_tokens: int, per_role: dict | None = None, max_calls: int | None = None):
        self.total = total_tokens
        self.per_role = dict(per_role or {})
        self.max_calls = max_calls
        self.used: dict[str, int] = {}
        self.used_total = 0
        self.calls = 0

    def _role_cap(self, agent: str) -> int | None:
        role = agent.split(":", 1)[0]
        return self.per_role.get(role)

    def check(self, agent: str) -> None:
        if self.used_total >= self.total:
            raise BudgetExceeded("total", agent)
        if self.max_calls is not None and self.calls >= self.max_calls:
            raise BudgetExceeded("calls", agent)
        cap = self._role_cap(agent)
        if cap is not None and self.used.get(agent, 0) >= cap:
            raise BudgetExceeded("agent", agent)

    def charge(self, agent: str, tokens: int) -> None:
        if isinstance(tokens, bool) or not isinstance(tokens, int) or tokens < 0:
            raise ValueError("tokens must be a non-negative integer (and not a bool)")
        self.used[agent] = self.used.get(agent, 0) + tokens
        self.used_total += tokens
        self.calls += 1

    def remaining(self, agent: str) -> int:
        total_left = max(0, self.total - self.used_total)
        cap = self._role_cap(agent)
        if cap is None:
            return total_left
        agent_left = max(0, cap - self.used.get(agent, 0))
        return min(total_left, agent_left)

    def summary(self) -> dict:
        return {
            "tokens": self.used_total,
            "calls": self.calls,
            "by_agent": {k: self.used[k] for k in sorted(self.used.keys())},
        }