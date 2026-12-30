from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    EmergencyResource,
    JournalCreateRequest,
    JournalDeleteResponse,
    JournalEntryResponse,
    JournalListResponse,
    JournalSuggestRequest,
    JournalSuggestResponse,
    JournalUpdateRequest,
    SessionDeleteResponse,
    SessionTurn,
    SessionTurnsResponse,
)
from app.models.db import check_database_connection, get_database_backend
from app.services.clerk_auth import ClerkAuthError, verify_clerk_token
from app.services.journal_service import JournalService
from app.services.narrative import AIResponseUnavailableError, build_reflection
from app.services.privacy import get_ner_backend_mode
from app.services.session_state import SessionStateStore

router = APIRouter()


def get_session_store(request: Request) -> SessionStateStore:
    return request.app.state.session_state


def get_journal_service(request: Request) -> JournalService:
    return request.app.state.journal_service


def _to_journal_entry_response(entry) -> JournalEntryResponse:
    return JournalEntryResponse(
        entry_id=entry.id,
        session_id=entry.session_id,
        selected_turn_ids=list(entry.selected_turn_ids),
        reasoning_labels=list(entry.reasoning_labels),
        entry_title=entry.entry_title,
        user_reflection_text=entry.user_reflection_text,
        summary_snapshot=entry.summary_snapshot,
        created_at=entry.created_at,
        updated_at=entry.updated_at,
    )


def get_current_user_id(
    authorization: Annotated[str | None, Header()] = None,
) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "auth_unauthorized", "message": "Missing bearer token."},
        )

    token = authorization.replace("Bearer ", "", 1)

    try:
        payload = verify_clerk_token(token)
        clerk_user_id = payload.get("sub")
        if clerk_user_id:
            return clerk_user_id
    except ClerkAuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "auth_unauthorized", "message": "Invalid or expired token."},
        ) from exc

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"code": "auth_unauthorized", "message": "Invalid or expired token."},
    )


@router.get("/")
def root() -> dict[str, str]:
    return {
        "name": "Sanctuary V2 API",
        "tagline": "Reflective conversation, not therapy or diagnosis.",
        "privacy": "Identity-stripped narrative processing enabled.",
    }


@router.get("/health")
def health() -> dict[str, str]:
    db_ok = check_database_connection()
    return {
        "status": "ok",
        "service": "sanctuary-v2-backend",
        "privacy_ner_backend": get_ner_backend_mode(),
        "language_alignment_layer": "enabled",
        "generation_scoring_layer": "enabled",
        "database_backend": get_database_backend(),
        "database_status": "ok" if db_ok else "error",
    }


@router.get("/auth/me")
def me(user_id: Annotated[str, Depends(get_current_user_id)]) -> dict[str, str]:
    return {"user_id": user_id}


@router.post("/chat", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    user_id: Annotated[str, Depends(get_current_user_id)],
    session_store: Annotated[SessionStateStore, Depends(get_session_store)],
) -> ChatResponse:
    try:
        session_id, response_text, stripped_input, mode, narrative_structure = build_reflection(
            payload.message,
            user_id=user_id,
            requested_session_id=payload.session_id,
            session_store=session_store,
            casual_mode=payload.casual_mode,
        )
    except AIResponseUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "ai_unavailable",
                "message": "Reflective model is temporarily unavailable. Please retry.",
            },
        ) from exc

    return ChatResponse(
        session_id=session_id,
        response_text=response_text,
        identity_stripped_input=stripped_input,
        safety_mode=mode,
        narrative_structure=narrative_structure,
    )


@router.get("/sessions/{session_id}/turns", response_model=SessionTurnsResponse)
def get_session_turns(
    session_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    session_store: Annotated[SessionStateStore, Depends(get_session_store)],
) -> SessionTurnsResponse:
    if not session_store.session_exists(user_id=user_id, session_id=session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "not_found", "message": "Session not found."},
        )

    turns = session_store.get_turns(user_id=user_id, session_id=session_id)
    session_turns: list[SessionTurn] = []
    for turn in turns:
        session_turns.append(
            SessionTurn(
                turn_id=turn["turn_id"],
                turn_index=turn["turn_index"],
                identity_stripped_input=turn["identity_stripped_input"],
                response_text=turn["response_text"],
                safety_mode=turn["safety_mode"],
                narrative_structure=turn["narrative_structure"],
                created_at=turn["created_at"],
            )
        )

    return SessionTurnsResponse(session_id=session_id, turns=session_turns)


@router.delete("/sessions/{session_id}", response_model=SessionDeleteResponse)
def delete_session(
    session_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    session_store: Annotated[SessionStateStore, Depends(get_session_store)],
) -> SessionDeleteResponse:
    deleted = session_store.delete_session(user_id=user_id, session_id=session_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "not_found", "message": "Session not found."},
        )

    return SessionDeleteResponse(session_id=session_id, deleted=True)


@router.post("/journal/suggest", response_model=JournalSuggestResponse)
def suggest_journal_entries(
    payload: JournalSuggestRequest,
    user_id: Annotated[str, Depends(get_current_user_id)],
    journal_service: Annotated[JournalService, Depends(get_journal_service)],
) -> JournalSuggestResponse:
    if not journal_service.session_exists(user_id=user_id, session_id=payload.session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "not_found", "message": "Session not found."},
        )

    turn_ids, labels = journal_service.suggest(
        user_id=user_id,
        session_id=payload.session_id,
        max_suggestions=payload.max_suggestions,
    )
    return JournalSuggestResponse(
        session_id=payload.session_id,
        suggested_turn_ids=turn_ids,
        reasoning_labels=labels,
    )


@router.post("/journal/create", response_model=JournalEntryResponse, status_code=status.HTTP_201_CREATED)
def create_journal_entry(
    payload: JournalCreateRequest,
    user_id: Annotated[str, Depends(get_current_user_id)],
    journal_service: Annotated[JournalService, Depends(get_journal_service)],
) -> JournalEntryResponse:
    try:
        entry = journal_service.create_entry(
            user_id=user_id,
            session_id=payload.session_id,
            selected_turn_ids=payload.selected_turn_ids,
            entry_title=payload.entry_title,
            user_reflection_text=payload.user_reflection_text,
        )
    except ValueError as exc:
        message = str(exc)
        if message == "Session not found.":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "not_found", "message": message},
            ) from exc
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "validation_error", "message": message},
        ) from exc

    return _to_journal_entry_response(entry)


@router.get("/journal", response_model=JournalListResponse)
def list_journal_entries(
    user_id: Annotated[str, Depends(get_current_user_id)],
    journal_service: Annotated[JournalService, Depends(get_journal_service)],
) -> JournalListResponse:
    entries = journal_service.list_entries(user_id=user_id)
    return JournalListResponse(entries=[_to_journal_entry_response(entry) for entry in entries])


@router.get("/journal/{entry_id}", response_model=JournalEntryResponse)
def get_journal_entry(
    entry_id: int,
    user_id: Annotated[str, Depends(get_current_user_id)],
    journal_service: Annotated[JournalService, Depends(get_journal_service)],
) -> JournalEntryResponse:
    entry = journal_service.get_entry(user_id=user_id, entry_id=entry_id)
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "not_found", "message": "Journal entry not found."},
        )

    return _to_journal_entry_response(entry)


@router.patch("/journal/{entry_id}", response_model=JournalEntryResponse)
def update_journal_entry(
    entry_id: int,
    payload: JournalUpdateRequest,
    user_id: Annotated[str, Depends(get_current_user_id)],
    journal_service: Annotated[JournalService, Depends(get_journal_service)],
) -> JournalEntryResponse:
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "validation_error", "message": "At least one field must be provided."},
        )

    entry = journal_service.update_entry(
        user_id=user_id,
        entry_id=entry_id,
        entry_title=updates.get("entry_title"),
        user_reflection_text=updates.get("user_reflection_text"),
        update_title="entry_title" in updates,
        update_reflection="user_reflection_text" in updates,
    )
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "not_found", "message": "Journal entry not found."},
        )

    return _to_journal_entry_response(entry)


@router.delete("/journal/{entry_id}", response_model=JournalDeleteResponse)
def delete_journal_entry(
    entry_id: int,
    user_id: Annotated[str, Depends(get_current_user_id)],
    journal_service: Annotated[JournalService, Depends(get_journal_service)],
) -> JournalDeleteResponse:
    deleted = journal_service.delete_entry(user_id=user_id, entry_id=entry_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "not_found", "message": "Journal entry not found."},
        )

    return JournalDeleteResponse(entry_id=entry_id, deleted=True)


@router.get("/resources/emergency", response_model=list[EmergencyResource])
def emergency_resources() -> list[EmergencyResource]:
    return [
        EmergencyResource(
            label="988 Suicide and Crisis Lifeline",
            region="United States",
            contact="Call or text 988",
            type="hotline",
        ),
        EmergencyResource(
            label="Crisis Text Line",
            region="US/UK/CA/IE",
            contact="Text HOME to 741741 (US)",
            type="text",
        ),
        EmergencyResource(
            label="International Hotline Directory",
            region="Global",
            contact="https://findahelpline.com",
            type="directory",
        ),
    ]
