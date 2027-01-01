"""Made-up (simulated) student context, with the fields from the software document (section 5.1).

The context is always labelled simulated. Real student context is never accepted.
"""
import random  # for the made-up values

PERIODS = ("normal_week", "exam_week", "deadline_week")  # the only allowed periods
MAX_FREE_MINUTES = 120  # free minutes run from 0 to 120
BAD_CONTEXT = "BAD_CONTEXT"  # rejection reason code


def simulated_context(seed=None):
    """One made-up context: simulated flag, period of term and free minutes."""
    rng = random.Random(seed)  # a fixed seed gives the same context every time
    return {"simulated": True,
            "period": rng.choice(PERIODS),
            "free_minutes": rng.randint(0, MAX_FREE_MINUTES)}


def context_problems(context):
    """Return ["BAD_CONTEXT"] if the context is not valid, otherwise an empty list."""
    if not isinstance(context, dict):
        return [BAD_CONTEXT]
    minutes = context.get("free_minutes")
    ok = (context.get("simulated") is True  # real context is rejected
          and context.get("period") in PERIODS  # only the three allowed periods
          and isinstance(minutes, int) and not isinstance(minutes, bool)  # a whole number
          and 0 <= minutes <= MAX_FREE_MINUTES)  # inside the allowed range
    return [] if ok else [BAD_CONTEXT]
