from threading import Lock

from fastapi import APIRouter, HTTPException

from app.schemas.api import (
    RepositoryRequest,
    RepositoryResponse
)

from app.services.repository_service import (
    prepare_repository,
    list_repositories,
    get_repository
)


router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"]
)

ingestion_lock = Lock()


@router.post(
    "/ingest",
    response_model=RepositoryResponse
)
def ingest_repository(request: RepositoryRequest):

    if not ingestion_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Another ingestion is in progress."
        )

    try:

        return prepare_repository(request.url)

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:

        print(f"[repository] Ingestion failed: {exc}")

        raise HTTPException(
            status_code=500,
            detail="Repository ingestion failed."
        ) from exc

    finally:

        ingestion_lock.release()


@router.get(
    "",
    response_model=list[RepositoryResponse]
)
def get_repositories():

    return list_repositories()


@router.get(
    "/details",
    response_model=RepositoryResponse
)
def repository_details(repository_id: str):

    try:

        return get_repository(
            repository_id
        ).metadata

    except KeyError as exc:

        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        ) from exc