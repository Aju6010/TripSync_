from conftest import sign_in


def test_group_invite_opens_member_only_chat_without_granting_trip_access(client):
    owner = sign_in(client)
    guest = sign_in(client, "rohan")
    outsider = sign_in(client, "aisha")
    admin = sign_in(client, "admin")
    group = client.post("/api/v1/groups", headers=owner, json={"name": "Chat test group"}).json()
    group_path = f"/api/v1/groups/{group['id']}"
    chat_path = f"{group_path}/chat"

    # Create the trip before inviting the guest so they have no trip membership.
    trip = client.post("/api/v1/trips", headers=owner, json={
        "name": "Tea weekend", "group_id": group["id"], "destination": "Munnar",
        "start_date": "2028-01-15", "end_date": "2028-01-16",
        "description": "Meet at the cafe before leaving.", "budget_pp": 5000,
    }).json()
    trip_path = f"/api/v1/trips/{trip['id']}"
    assert client.post(f"{trip_path}/itinerary", headers=owner, json={
        "title": "Tea museum", "day": 1, "time": "09:00", "location": "Munnar",
        "description": "Private organiser note", "url": "https://example.org/private",
    }).status_code == 201
    shared = client.post(chat_path, headers=owner, json={"trip_id": trip["id"]})
    assert shared.status_code == 201
    assert shared.json()["plan"]["itinerary"] == [
        {"day": 1, "time": "09:00", "title": "Tea museum", "location": "Munnar"},
    ]
    assert shared.json()["plan"]["budget_pp"] == 5000
    assert "expenses" not in shared.json()["plan"]
    assert client.post(chat_path, headers=owner, json={"body": "Welcome!"}).status_code == 201
    assert client.get(chat_path, headers=admin).status_code == 403

    invite = client.post(f"{group_path}/invitations", headers=owner, json={"email": "rohan@tripsync.demo"}).json()
    token = invite["share_url"].rsplit("/", 1)[-1]
    respond = f"/api/v1/groups/invitations/{token}/respond"
    assert client.get("/api/v1/groups/invitations", headers=guest).json()[0]["share_url"] == invite["share_url"]
    assert client.get("/api/v1/groups/invitations", headers=outsider).json() == []
    assert client.get(chat_path, headers=guest).status_code == 403
    assert client.post(chat_path, headers=guest, json={"body": "Not accepted yet."}).status_code == 403
    assert client.post(respond, headers=outsider, json={"action": "accept"}).status_code == 404
    assert client.post(respond, headers=guest, json={"action": "decline"}).status_code == 422

    accepted = client.post(respond, headers=guest, json={"action": "accept"})
    assert accepted.status_code == 200
    assert accepted.json()["group_id"] == group["id"]
    assert client.get("/api/v1/groups/invitations", headers=guest).json() == []
    assert client.post(respond, headers=guest, json={"action": "accept"}).status_code == 404

    messages = client.get(chat_path, headers=guest).json()["messages"]
    assert messages[0]["plan"]["name"] == "Tea weekend"
    assert messages[1]["body"] == "Welcome!"
    assert client.get(trip_path, headers=guest).status_code == 403
    assert client.get(f"{trip_path}/discussion", headers=guest).status_code == 403
    assert client.post(chat_path, headers=guest, json={"trip_id": trip["id"]}).status_code == 404
    assert client.post(chat_path, headers=guest, json={"body": "  "}).status_code == 422
    assert client.post(chat_path, headers=guest, json={"body": "I'll bring snacks."}).status_code == 201
    assert client.get(chat_path, headers=owner).json()["messages"][-1]["body"] == "I'll bring snacks."

    assert client.delete(f"{group_path}/members/{invite['id']}", headers=owner).status_code == 200
    assert client.get(chat_path, headers=guest).status_code == 403
    assert client.post(chat_path, headers=guest, json={"body": "No longer a member"}).status_code == 403
