"""Performance metric calculations for model responses."""

import math

NANOSECONDS_PER_SECOND = 1_000_000_000


def _valid_number(value) -> bool:
    """Return True for a finite, non-negative int or float (bool excluded)."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value >= 0
    )


def calculate_metrics(
    response_time: float,
    eval_count: int,
    eval_duration: int,
) -> dict:
    """Calculate response performance metrics.

    Args:
        response_time: Total response time in seconds.
        eval_count: Number of generated tokens.
        eval_duration: Token generation time in nanoseconds.

    Returns:
        {
            "response_time": float | None,
            "generated_tokens": int | None,
            "tokens_per_second": float | None,
        }

    Missing, invalid or negative values become None. tokens_per_second is
    None when eval_duration is missing or zero, or when no tokens exist.
    """
    time_value = round(float(response_time), 3) if _valid_number(response_time) else None
    tokens = int(eval_count) if _valid_number(eval_count) else None

    tokens_per_second = None
    if tokens is not None and _valid_number(eval_duration) and eval_duration > 0:
        tokens_per_second = round(tokens / (eval_duration / NANOSECONDS_PER_SECOND), 2)

    return {
        "response_time": time_value,
        "generated_tokens": tokens,
        "tokens_per_second": tokens_per_second,
    }