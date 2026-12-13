from datetime import timedelta

from app import main
from app.account_deletion import finish_account_cleanup
from app.auth_db import AuthUser
from app.models import (
    AccountCleanup, AuthToken, Conversation, Document, GroupChatMessage, GroupMember,
    Review, TravelGroup, Trip, TripMember, User, UserSession, utcnow,
)
from app.nosql import NoSQLStore
from app.seed import seed
from conftest import sign_in


EMAIL = "delete-me@example.org"
PASSWORD = "Test account password 2026!"
DELETE_ACCOUNT = "/api/v1/auth/delete-account"


def register(client):
    response = client.post("/api/v1/auth/register", json={
        "name": "Account deletion test", "email": EMAIL, "password": PASSWORD,
    })
    assert response.status_code == 201
    return response.json()["user"]["id"], {"Authorization": "Bearer " + response.json()["access_token"]}


def test_self_deletion_scrubs_account_and_transfers_shared_plans(client, db, auth_db, monkeypatch, tmp_path):
    user_id, headers = register(client)
    guest = sign_in(client, "rohan")
    store = NoSQLStore(file_path=tmp_path / "nosql.json")
    monkeypatch.setattr(main, "nosql_store", store)
    store.insert_one("agent_runs", {"user_id": user_id, "query": "Private prompt"})
    store.insert_one("agent_runs", {"user_id": 2, "query": "Keep this prompt"})
    db.add(Conversation(user_id=user_id, messages=[{"text": "Private conversation"}]))
    db.commit()

    group = client.post("/api/v1/groups", headers=headers, json={"name": "Shared group"}).json()
    group_url = f"/api/v1/groups/{group['id']}"
    invite = client.post(f"{group_url}/invitations", headers=headers, json={"email": "rohan@tripsync.demo"}).json()
    token = invite["share_url"].rsplit("/", 1)[-1]
    assert client.post(f"/api/v1/groups/invitations/{token}/respond", headers=guest, json={"action": "accept"}).status_code == 200
    assert client.post(f"{group_url}/chat", headers=headers, json={"body": "My private chat message"}).status_code == 201
    assert client.post(f"{group_url}/chat", headers=guest, json={"body": "Keep the other member's chat"}).status_code == 201
    trip = client.post("/api/v1/trips", headers=headers, json={
        "name": "Shared trip", "group_id": group["id"], "destination": "Munnar",
    }).json()
    trip_url = f"/api/v1/trips/{trip['id']}"
    assert client.post(f"{trip_url}/interest", headers=guest, json={"interest": "interested"}).status_code == 200
    assert client.post(f"{trip_url}/itinerary", headers=headers, json={
        "title": "Stay on the itinerary", "day": 1,
    }).status_code == 201
    assert client.post("/api/v1/documents", headers=headers, files={
        "file": ("account-test.pdf", b"%PDF-1.4\n%%EOF\n", "application/pdf"),
    }).status_code == 201
    assert client.post("/api/v1/destinations/munnar/reviews", headers=headers, json={
        "rating": 4, "title": "Remove me", "body": "This review should be removed.",
    }).status_code == 201
    second_login = client.post("/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD}).json()
    second_session = {"Authorization": "Bearer " + second_login["access_token"]}

    assert client.post(DELETE_ACCOUNT, headers=headers, json={"password": PASSWORD, "confirmation": "no"}).status_code == 422
    assert client.post(DELETE_ACCOUNT, headers=headers, json={"password": "wrong", "confirmation": "DELETE"}).status_code == 403
    assert client.get("/api/v1/auth/me", headers=second_session).status_code == 200
    deleted = client.post(DELETE_ACCOUNT, headers=headers, json={"password": PASSWORD, "confirmation": "DELETE"})
    assert deleted.status_code == 200, deleted.text
    assert deleted.json() == {"status": "deleted"}
    for session in (headers, second_session):
        assert client.get("/api/v1/auth/me", headers=session).status_code == 401
    assert client.post("/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD}).status_code == 401
    assert auth_db.get(AuthUser, EMAIL) is None
    db.expire_all()
    profile = db.get(User, user_id)
    assert profile.role == "deleted" and profile.email != EMAIL and profile.preferences == {}
    for model, column in (
        (AuthToken, "user_id"), (UserSession, "user_id"), (Conversation, "user_id"),
        (Review, "user_id"), (Document, "owner_id"), (GroupChatMessage, "author_id"),
        (GroupMember, "user_id"), (TripMember, "user_id"), (AccountCleanup, "user_id"),
    ):
        assert db.query(model).filter_by(**{column: user_id}).count() == 0
    assert store.find("agent_runs", {"user_id": user_id}) == []
    assert NoSQLStore(file_path=tmp_path / "nosql.json").find("agent_runs", {"user_id": user_id}) == []
    assert len(store.find("agent_runs", {"user_id": 2})) == 1
    guest_id = client.get("/api/v1/auth/me", headers=guest).json()["id"]
    assert db.get(TravelGroup, group["id"]).owner_id == guest_id
    assert db.get(Trip, trip["id"]).owner_id == guest_id
    assert client.get(trip_url, headers=guest).json()["itinerary"][0]["title"] == "Stay on the itinerary"
    assert [row["body"] for row in client.get(f"{group_url}/chat", headers=guest).json()["messages"]] == [
        "Keep the other member's chat",
    ]
    replacement_id, _ = register(client)
    assert replacement_id != user_id


def test_cleanup_failure_disables_login_and_keeps_a_retry_job(client, db, auth_db, monkeypatch, tmp_path):
    user_id, headers = register(client)
    db.add(Document(owner_id=user_id, filename="remote.pdf", media_type="application/pdf",
                    size=1, content=b"", storage_key="test/remote-object"))
    db.commit()
    store = NoSQLStore(file_path=tmp_path / "nosql.json")
    monkeypatch.setattr(main, "nosql_store", store)

    def unavailable(_key):
        raise OSError("test storage is unavailable")

    monkeypatch.setattr(main.document_storage, "delete", unavailable)
    response = client.post(DELETE_ACCOUNT, headers=headers, json={"password": PASSWORD, "confirmation": "DELETE"})
    assert response.status_code == 202
    assert response.json() == {"status": "cleanup_pending"}
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401
    assert client.post("/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD}).status_code == 401
    db.expire_all()
    pending = db.get(AccountCleanup, user_id)
    assert pending.storage_keys == ["test/remote-object"]
    pending.next_attempt_at = utcnow() - timedelta(seconds=1)
    db.commit()
    deleted_keys = []
    monkeypatch.setattr(main.document_storage, "delete", deleted_keys.append)
    assert finish_account_cleanup(db, auth_db, user_id, main.document_storage, store)
    assert deleted_keys == ["test/remote-object"]
    assert db.get(AccountCleanup, user_id) is None
    assert auth_db.get(AuthUser, EMAIL) is None


def test_last_administrator_cannot_delete_the_only_admin_account(client):
    account = next(row for row in main.DEMO_ACCOUNTS if row["role"] == "admin")
    headers = sign_in(client, "admin")
    result = client.post(DELETE_ACCOUNT, headers=headers, json={
        "password": account["password"], "confirmation": "DELETE",
    })
    assert result.status_code == 409
    assert client.get("/api/v1/auth/me", headers=headers).json()["role"] == "admin"


def test_restarting_does_not_reactivate_a_removed_demo_account(client, db, auth_db):
    account = next(row for row in main.DEMO_ACCOUNTS if row["email"] == "kabir@tripsync.demo")
    headers = sign_in(client, "kabir")
    assert client.post(DELETE_ACCOUNT, headers=headers, json={
        "password": account["password"], "confirmation": "DELETE",
    }).status_code == 200
    seed(db, auth_db)
    assert auth_db.get(AuthUser, account["email"]) is None
    assert client.post("/api/v1/auth/login", json={
        "email": account["email"], "password": account["password"],
    }).status_code == 401
