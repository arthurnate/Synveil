from datetime import datetime, timezone
from threading import Lock


audit_events: dict[str, list[dict]] = {}

event_lock = Lock()


def emit_event(
    audit_id: str,
    event_type: str,
    data: dict
):

    with event_lock:

        events = audit_events.setdefault(
            audit_id, []
        )

        event = {
            "id": len(events) + 1,
            "type": event_type,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "data": data
        }

        events.append(event)
        


def get_events(
    audit_id: str,
    after_id: int = 0
) -> list[dict]:

    with event_lock:

        return [
            event
            for event in audit_events.get(audit_id, [])
            if event["id"] > after_id
        ]