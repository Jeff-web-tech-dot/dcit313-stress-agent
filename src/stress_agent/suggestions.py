"""The fixed suggestion library. The agent never writes free text: every tip comes from this list.

Each tip takes a known number of minutes, so it can be matched to the free minutes in the context.
The wording is wellness advice only. It never mentions a condition.
"""

LIBRARY = (  # longest first
    {"id": "walk_10", "minutes": 10, "text": "Take a 10-minute walk away from your screen."},
    {"id": "breathing_5", "minutes": 5, "text": "Take 5 minutes of slow breathing."},
    {"id": "pause_1", "minutes": 1, "text": "Pause for 1 minute: unclench your jaw and relax your shoulders."},
    {"id": "breath_0", "minutes": 0, "text": "No time to spare? Take one slow breath and relax your shoulders."},
)


def pick_suggestion(free_minutes):
    """Return the longest tip that fits in the free minutes. With 0 free minutes it is the no-time tip."""
    if not isinstance(free_minutes, int) or isinstance(free_minutes, bool) or free_minutes < 0:
        raise ValueError("free_minutes must be a whole number of 0 or more.")
    for tip in LIBRARY:  # longest first
        if tip["minutes"] <= free_minutes:
            return tip
    return LIBRARY[-1]  # never reached, because the last tip needs 0 minutes
