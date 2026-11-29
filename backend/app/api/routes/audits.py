from fastapi import (
    APIRouter,
    HTTPException,
    BackgroundTasks
)

from app.schemas.api import AuditRequest, AuditResponse

from app.services.audit_service import (
    create_audit,
    execute_audit,
    get_audit
)

import asyncio
import json

from fastapi import Request
from sse_starlette.sse import EventSourceResponse

from app.services.event_service import get_events


router = APIRouter(
    prefix="/audits",
    tags=["Audits"]
)


@router.post(
    "/start",
    response_model=AuditResponse,
    status_code=202
)
def start_audit(
    request: AuditRequest,
    background_tasks: BackgroundTasks
):

    try:

        audit = create_audit(request)

    except KeyError as exc:

        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        ) from exc

    except RuntimeError as exc:

        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc

    background_tasks.add_task(
        execute_audit,
        audit.audit_id
    )

    return audit


@router.get(
    "/{audit_id}",
    response_model=AuditResponse
)
def audit_details(audit_id: str):

    try:

        return get_audit(audit_id)

    except KeyError as exc:

        raise HTTPException(
            status_code=404,
            detail="Audit not found."
        ) from exc

@router.get("/{audit_id}/events")
async def stream_audit_events(
    audit_id: str,
    request: Request
):

    try:
        get_audit(audit_id)

    except KeyError as exc:

        raise HTTPException(
            status_code=404,
            detail="Audit not found."
        ) from exc

    async def event_generator():

        last_id = 0

        while True:

            if await request.is_disconnected():
                break

            events = get_events(
                audit_id,
                after_id=last_id
            )

            for event in events:

                last_id = event["id"]

                yield {
                    "id": str(event["id"]),
                    "event": event["type"],
                    "data": json.dumps(event)
                }

                if event["type"] in {
                    "audit_completed",
                    "audit_failed"
                }:
                    return

            await asyncio.sleep(0.5)

    return EventSourceResponse(
        event_generator()
    )
