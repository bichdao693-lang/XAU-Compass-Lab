from __future__ import annotations

import asyncio
from pathlib import Path
import sys
import uuid

import httpx


API_ROOT = Path(__file__).resolve().parents[1]

if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.auth.dependencies import get_current_user
from app.auth.models import Role, User
from app.auth.security import hash_password
from app.database import get_session
from app.main import app


def _seed_user(db_session, *, username: str, roles: list[str]) -> User:
    user = User(
        username=username,
        password_hash=hash_password("note-test-password"),
        roles=[Role(name=role) for role in roles],
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


async def _request(
    db_session,
    method: str,
    path: str,
    *,
    user: User | None = None,
    json: dict[str, object] | None = None,
    params: dict[str, object] | None = None,
) -> httpx.Response:
    def override_db():
        yield db_session

    app.dependency_overrides[get_session] = override_db
    if user is not None:
        app.dependency_overrides[get_current_user] = lambda: user
    transport = httpx.ASGITransport(app=app)
    try:
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.request(method, path, json=json, params=params)
    finally:
        app.dependency_overrides.clear()


def _create_note(db_session, user: User, *, title: str, content: str) -> dict[str, object]:
    response = asyncio.run(
        _request(
            db_session,
            "POST",
            "/api/v1/notes",
            user=user,
            json={"title": title, "content": content},
        )
    )
    assert response.status_code == 201
    return response.json()["data"]


def test_notes_require_authentication_and_viewer_cannot_write(db_session) -> None:
    viewer = _seed_user(db_session, username="notes_viewer", roles=["viewer"])

    unauth = asyncio.run(_request(db_session, "GET", "/api/v1/notes"))
    assert unauth.status_code == 401
    assert unauth.json()["error"]["code"] == "AUTH_REQUIRED"

    listed = asyncio.run(_request(db_session, "GET", "/api/v1/notes", user=viewer))
    assert listed.status_code == 200
    assert listed.json()["data"] == {"items": [], "total": 0, "page": 1, "page_size": 20}

    created = asyncio.run(
        _request(
            db_session,
            "POST",
            "/api/v1/notes",
            user=viewer,
            json={"title": "Blocked", "content": "Should not persist"},
        )
    )
    assert created.status_code == 403
    assert created.json()["error"]["code"] == "AUTH_FORBIDDEN"


def test_notes_crud_enforces_ownership_and_admin_override(db_session) -> None:
    trader_a = _seed_user(db_session, username="notes_trader_a", roles=["trader"])
    trader_b = _seed_user(db_session, username="notes_trader_b", roles=["trader"])
    admin = _seed_user(db_session, username="notes_admin", roles=["admin"])
    viewer = _seed_user(db_session, username="notes_reader", roles=["viewer"])

    note = _create_note(db_session, trader_a, title="XAU outlook", content="Initial research.")
    note_id = note["id"]
    assert note["title"] == "XAU outlook"
    assert note["content"] == "Initial research."
    assert note["created_by"] == str(trader_a.id)
    assert note["created_at"]
    assert note["updated_at"]

    detail = asyncio.run(_request(db_session, "GET", f"/api/v1/notes/{note_id}", user=viewer))
    assert detail.status_code == 200
    assert detail.json()["data"]["id"] == note_id

    forbidden_patch = asyncio.run(
        _request(
            db_session,
            "PATCH",
            f"/api/v1/notes/{note_id}",
            user=trader_b,
            json={"title": "Hijacked"},
        )
    )
    assert forbidden_patch.status_code == 403
    assert forbidden_patch.json()["error"]["code"] == "AUTH_FORBIDDEN"

    forbidden_delete = asyncio.run(_request(db_session, "DELETE", f"/api/v1/notes/{note_id}", user=trader_b))
    assert forbidden_delete.status_code == 403

    patched = asyncio.run(
        _request(
            db_session,
            "PATCH",
            f"/api/v1/notes/{note_id}",
            user=trader_a,
            json={"content": "Updated research."},
        )
    )
    assert patched.status_code == 200
    assert patched.json()["data"]["title"] == "XAU outlook"
    assert patched.json()["data"]["content"] == "Updated research."

    admin_patched = asyncio.run(
        _request(
            db_session,
            "PATCH",
            f"/api/v1/notes/{note_id}",
            user=admin,
            json={"title": "Admin edited"},
        )
    )
    assert admin_patched.status_code == 200
    assert admin_patched.json()["data"]["title"] == "Admin edited"

    deleted = asyncio.run(_request(db_session, "DELETE", f"/api/v1/notes/{note_id}", user=admin))
    assert deleted.status_code == 200
    assert deleted.json()["data"] == {"id": note_id, "deleted": True}

    missing = asyncio.run(_request(db_session, "GET", f"/api/v1/notes/{note_id}", user=viewer))
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"


def test_notes_list_supports_q_and_pagination(db_session) -> None:
    trader = _seed_user(db_session, username="notes_search_trader", roles=["trader"])
    viewer = _seed_user(db_session, username="notes_search_viewer", roles=["viewer"])

    _create_note(db_session, trader, title="Alpha momentum", content="Fed watch.")
    _create_note(db_session, trader, title="Beta breakout", content="Gold and silver.")
    _create_note(db_session, trader, title="Gamma risk", content="Dollar strength.")

    q_title = asyncio.run(_request(db_session, "GET", "/api/v1/notes", user=viewer, params={"q": "ALPHA"}))
    assert q_title.status_code == 200
    assert q_title.json()["data"]["total"] == 1
    assert q_title.json()["data"]["items"][0]["title"] == "Alpha momentum"

    q_content = asyncio.run(_request(db_session, "GET", "/api/v1/notes", user=viewer, params={"q": "silver"}))
    assert q_content.status_code == 200
    assert q_content.json()["data"]["total"] == 1
    assert q_content.json()["data"]["items"][0]["title"] == "Beta breakout"

    paged = asyncio.run(
        _request(db_session, "GET", "/api/v1/notes", user=viewer, params={"page": 2, "page_size": 1})
    )
    assert paged.status_code == 200
    assert paged.json()["data"]["total"] == 3
    assert paged.json()["data"]["page"] == 2
    assert paged.json()["data"]["page_size"] == 1
    assert len(paged.json()["data"]["items"]) == 1

    unknown = asyncio.run(_request(db_session, "GET", f"/api/v1/notes/{uuid.uuid4()}", user=viewer))
    assert unknown.status_code == 404
