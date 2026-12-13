from app.models import Notification, User
from conftest import sign_in


def notices(client, headers):
    return client.get("/api/v1/notifications", headers=headers).json()


def test_invite_and_trip_notifications_point_to_the_right_pages(client):
    owner = sign_in(client, "maya")
    guest = sign_in(client, "rohan")
    group = client.post("/api/v1/groups", headers=owner, json={"name": "Trip planners"}).json()
    assert client.post(f"/api/v1/groups/{group['id']}/invitations", headers=owner, json={
        "email": "rohan@tripsync.demo",
    }).status_code == 201
    group_notice = next(row for row in notices(client, guest) if row["kind"] == "group")
    assert group_notice["link"] == "/groups#group-invitations"
    path = f"/api/v1/notifications/{group_notice['id']}/read"
    assert client.patch(path, headers=owner).status_code == 404
    assert client.patch(path, headers=guest).json()["read"] is True

    trip = client.post("/api/v1/trips", headers=owner, json={"name": "Trip for notification testing"}).json()
    base = f"/trips/{trip['id']}"
    api = f"/api/v1{base}"
    assert client.post(f"{api}/members", headers=owner, json={"email": "rohan@tripsync.demo"}).status_code == 200
    assert next(row for row in notices(client, guest) if row["title"].startswith("Trip invitation:"))["link"] == base
    assert client.post(f"{api}/interest", headers=guest, json={"interest": "interested"}).status_code == 200
    assert next(row for row in notices(client, owner) if "responded to" in row["title"])["link"] == f"{base}/participants"
    assert client.post(f"{api}/discussion", headers=owner, json={"body": "Meet at the station."}).status_code == 201
    assert next(row for row in notices(client, guest) if "New discussion" in row["title"])["link"] == f"{base}/discussion"

    people = {row["email"]: row["user_id"] for row in client.get(api, headers=owner).json()["members"]}
    assert client.post(f"{api}/settlements", headers=owner, json={
        "from_user_id": people["rohan@tripsync.demo"],
        "to_user_id": people["maya@tripsync.demo"],
        "amount": 100,
    }).status_code == 201
    assert next(row for row in notices(client, guest) if row["kind"] == "expense")["link"] == f"{base}/expenses"


def test_legacy_or_external_links_fall_back_to_internal_sections(client, db):
    owner = sign_in(client, "maya")
    account = db.query(User).filter_by(email="maya@tripsync.demo").one()
    db.add_all([
        Notification(user_id=account.id, kind="group", title="Old invite", body="", link="/groups"),
        Notification(user_id=account.id, kind="review", title="Old review", body="", link="https://example.com"),
        Notification(user_id=account.id, kind="unknown", title="Old alert", body="", link="//example.com"),
    ])
    db.commit()
    links = {row["title"]: row["link"] for row in notices(client, owner)}
    assert links["Old invite"] == "/groups#group-invitations"
    assert links["Old review"] == "/discover"
    assert links["Old alert"] == "/notifications"
