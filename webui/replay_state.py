"""Shared normalization helpers for event selection in synchronized replays."""


def event_order(event):
    """Return the source event's recorded order without inventing a timestamp."""
    return event.get("event_index", event.get("sequence_number", 0))


def attempt_ids(events):
    """Stable, sorted attempt identifiers present in a recorded event sequence."""
    return sorted({event.get("attempt") for event in events
                   if event.get("attempt") is not None})


def resolve_selection(events, attempt=None, event_index=None):
    """Normalize an attempt/event pair to a real event in the supplied recording."""
    ordered = sorted(events, key=event_order)
    attempts = attempt_ids(ordered)
    if not attempts:
        return None
    canonical_attempt = next((value for value in attempts
                              if str(value) == str(attempt)), None)
    if canonical_attempt is None:
        canonical_attempt = attempts[0]
    rows = [event for event in ordered if event.get("attempt") == canonical_attempt]
    selected = next((event for event in rows
                     if event_order(event) == event_index), None)
    if selected is None:
        selected = rows[0]
    return {"attempt": canonical_attempt, "index": event_order(selected)}


def event_position(events, attempt, event_index):
    """Return the list position for an exact selected event, or None if absent."""
    return next((position for position, event in enumerate(events)
                 if event.get("attempt") == attempt and event_order(event) == event_index), None)
