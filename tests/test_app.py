from fastapi.testclient import TestClient
import pytest

from src.app import app, reset_activities


@pytest.fixture(autouse=True)
def isolate_activity_state():
    """Ensure each test runs against a fresh in-memory dataset."""
    reset_activities()
    yield
    reset_activities()


@pytest.fixture
def client():
    return TestClient(app)


def test_get_activities_returns_catalog(client):
    response = client.get("/activities")

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)
    assert "Chess Club" in payload
    assert "participants" in payload["Chess Club"]


def test_signup_for_activity_success(client):
    email = "newstudent@mergington.edu"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}

    activities_payload = client.get("/activities").json()
    assert email in activities_payload["Chess Club"]["participants"]


def test_unregister_from_activity_success(client):
    email = "michael@mergington.edu"

    response = client.delete(
        "/activities/Chess%20Club/participants",
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}

    activities_payload = client.get("/activities").json()
    assert email not in activities_payload["Chess Club"]["participants"]


def test_root_redirects_to_static_index(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"
