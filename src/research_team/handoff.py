class HandoffError(RuntimeError):
    """Raised when a worker fails after exhausting retries."""


def validate_result(payload: dict, required_keys: tuple[str, ...] = ("claim", "quote", "url")) -> dict:
    """Ensure a worker result is a dict containing non-empty required string fields."""
    if not isinstance(payload, dict):
        raise ValueError("worker result must be a dict")
    for key in required_keys:
        val = payload.get(key)
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"missing or blank required field: {key}")
    return payload


def handoff(worker_fn, context: dict, retries: int = 1):
    """Execute worker_fn with scoped context, retrying transient/validation failures."""
    scoped_context = dict(context)
    last_err: Exception | None = None

    for attempt in range(retries + 1):
        try:
            attempt_ctx = dict(scoped_context)
            if attempt > 0 and last_err is not None:
                attempt_ctx["revision_feedback"] = str(last_err)
            raw_result = worker_fn(attempt_ctx)
            return validate_result(raw_result)
        except Exception as exc:
            last_err = exc

    raise HandoffError(f"handoff failed after {retries + 1} attempt(s): {last_err}") from last_err