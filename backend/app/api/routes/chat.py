from fastapi import APIRouter, HTTPException

from app.schemas.api import (
    ChatRequest,
    ChatResponse
)

from app.services.chat_service import (
    chat_with_repository
)


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post(
    "",
    response_model=ChatResponse
)
def repository_chat(request: ChatRequest):

    try:

        return chat_with_repository(request)

    except KeyError as exc:

        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        ) from exc

    except Exception as exc:

        print(f"[chat] Execution failed: {exc}")

        raise HTTPException(
            status_code=500,
            detail="Chat execution failed."
        ) from exc