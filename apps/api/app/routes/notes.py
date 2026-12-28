from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.auth.dependencies import require_trader, require_viewer
from app.auth.models import User
from app.database import get_session, utcnow
from app.models import ResearchNote
from app.schemas import (
    ApiException,
    PaginatedData,
    ResearchNoteCreateRequest,
    ResearchNoteData,
    ResearchNoteDeleteData,
    ResearchNoteUpdateRequest,
    success_response,
)
from app.services.core_api import contains_ilike_pattern


router = APIRouter(prefix="/notes", tags=["research-notes"])


def _serialize_note(note: ResearchNote) -> ResearchNoteData:
    return ResearchNoteData(
        id=note.id,
        title=note.title,
        content=note.content,
        created_by=note.created_by,
        created_at=note.created_at,
        updated_at=note.updated_at,
    )


def _get_note_or_404(session: Session, note_id: UUID) -> ResearchNote:
    note = session.get(ResearchNote, note_id)
    if note is None:
        raise ApiException(
            status_code=status.HTTP_404_NOT_FOUND,
            code="NOT_FOUND",
            message="Research note not found.",
            detail={"note_id": str(note_id)},
        )
    return note


def _require_owner_or_admin(note: ResearchNote, current_user: User) -> None:
    is_admin = any(role.name == "admin" for role in current_user.roles)
    if note.created_by != current_user.id and not is_admin:
        raise ApiException(
            status_code=status.HTTP_403_FORBIDDEN,
            code="AUTH_FORBIDDEN",
            message="User does not have permission to modify or delete this research note.",
            detail={"note_id": str(note.id)},
        )


@router.get("", dependencies=[Depends(require_viewer)])
def list_notes(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    q: str | None = None,
    session: Session = Depends(get_session),
):
    stmt = select(ResearchNote)
    if q is not None and q.strip():
        pattern = contains_ilike_pattern(q)
        stmt = stmt.where(
            or_(
                ResearchNote.title.ilike(pattern, escape="\\"),
                ResearchNote.content.ilike(pattern, escape="\\"),
            )
        )
    total = session.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
    notes = session.execute(
        stmt.order_by(ResearchNote.created_at.desc(), ResearchNote.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()
    return success_response(
        PaginatedData[ResearchNoteData](
            items=[_serialize_note(note) for note in notes],
            total=total,
            page=page,
            page_size=page_size,
        )
    )


@router.post("")
def create_note(
    payload: ResearchNoteCreateRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_trader),
):
    note = ResearchNote(
        title=payload.title,
        content=payload.content,
        created_by=current_user.id,
    )
    session.add(note)
    session.commit()
    session.refresh(note)
    return success_response(_serialize_note(note), status_code=status.HTTP_201_CREATED)


@router.get("/{note_id}", dependencies=[Depends(require_viewer)])
def read_note(note_id: UUID, session: Session = Depends(get_session)):
    return success_response(_serialize_note(_get_note_or_404(session, note_id)))


@router.patch("/{note_id}")
def update_note(
    note_id: UUID,
    payload: ResearchNoteUpdateRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_trader),
):
    note = _get_note_or_404(session, note_id)
    _require_owner_or_admin(note, current_user)
    updates = {
        key: value
        for key, value in payload.model_dump(exclude_unset=True).items()
        if value is not None
    }
    if updates:
        for key, value in updates.items():
            setattr(note, key, value)
        note.updated_at = utcnow()
        session.commit()
        session.refresh(note)
    return success_response(_serialize_note(note))


@router.delete("/{note_id}")
def delete_note(
    note_id: UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_trader),
):
    note = _get_note_or_404(session, note_id)
    _require_owner_or_admin(note, current_user)
    session.delete(note)
    session.commit()
    return success_response(ResearchNoteDeleteData(id=note_id))
