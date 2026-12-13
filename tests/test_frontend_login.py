from pathlib import Path


def test_sign_in_renderer_does_not_expose_seeded_accounts_or_credentials():
    source = (Path(__file__).resolve().parents[1] / "frontend" / "app.js").read_text(encoding="utf-8")
    renderer = source.split("function renderAuth", 1)[1].split("function signOut", 1)[0]
    for detail in (
        "Maya Kapoor",
        "maya@tripsync.demo",
        "Rohan Mehta",
        "rohan@tripsync.demo",
        "aisha@tripsync.demo",
        "kabir@tripsync.demo",
        "admin@tripsync.demo",
        "OR OPEN A DEMO WORKSPACE",
    ):
        assert detail not in renderer
    assert 'data-form="${register?\'register\':\'login\'}"' in renderer


def test_tripsync_brand_returns_to_landing_or_home_by_session_state():
    root = Path(__file__).resolve().parents[1]
    source = (root / "frontend" / "app.js").read_text(encoding="utf-8")
    landing = source.split("function renderLanding()", 1)[1].split("function renderAuth", 1)[0]
    auth = source.split("function renderAuth", 1)[1].split("function appRoute", 1)[0]
    shell = source.split("function shell(", 1)[1].split("async function start", 1)[0]
    assert 'class="travel-brand" href="#landing-top"' in landing
    assert 'class="brand auth-brand" href="/"' in auth
    assert 'class="brand brand-button" type="button" data-page="home"' in shell
    assert 'class="crumb" type="button" data-page="home"' in shell
    styles = (root / "frontend" / "styles.css").read_text(encoding="utf-8")
    assert ".topbar .crumb { display: inline-flex" in styles


def test_offline_vault_shell_and_service_worker_are_served_without_api_caching(client):
    offline=client.get("/offline.html")
    worker=client.get("/service-worker.js")
    assert offline.status_code==200 and "Offline travel vault" in offline.text
    assert worker.status_code==200
    assert worker.headers.get("Service-Worker-Allowed")=="/"
    assert "url.pathname.startsWith('/api/')" in worker.text
    assert "caches.match('/offline.html')" in worker.text
