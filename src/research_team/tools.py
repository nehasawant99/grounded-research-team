import json


class ToolBox:
    """Typed, cached, and call-capped tool runner."""

    def __init__(self, tools: dict[str, callable] | None = None, max_calls_per_agent: int = 10):
        self._tools: dict[str, callable] = dict(tools or {})
        self.max_calls_per_agent = max_calls_per_agent
        self._cache: dict[str, object] = {}
        self._agent_calls: dict[str, int] = {}

    def register(self, name: str, fn: callable) -> None:
        self._tools[name] = fn

    def call(self, agent: str, tool_name: str, args: dict) -> dict:
        if not isinstance(args, dict):
            return {"ok": False, "error": "args must be a dict", "cached": False}

        count = self._agent_calls.get(agent, 0)
        if count >= self.max_calls_per_agent:
            return {"ok": False, "error": f"tool cap reached for {agent}", "cached": False}

        fn = self._tools.get(tool_name)
        if fn is None:
            return {"ok": False, "error": f"unknown tool: {tool_name}", "cached": False}

        cache_key = json.dumps({"tool": tool_name, "args": args}, sort_keys=True, default=str)
        if cache_key in self._cache:
            return {"ok": True, "data": self._cache[cache_key], "cached": True}

        self._agent_calls[agent] = count + 1
        try:
            data = fn(**args)
            self._cache[cache_key] = data
            return {"ok": True, "data": data, "cached": False}
        except Exception as exc:
            return {"ok": False, "error": str(exc), "cached": False}