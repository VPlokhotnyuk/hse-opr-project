import os

import pytest

os.environ["DATA_FILE"] = "/tmp/test_links.json"

from app import app  # noqa: E402


@pytest.fixture()
def client():
    if os.path.exists("/tmp/test_links.json"):
        os.remove("/tmp/test_links.json")
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_shorten_and_redirect(client):
    resp = client.post("/shorten", json={"url": "https://example.com/page"})
    assert resp.status_code == 201
    code = resp.get_json()["code"]

    resp = client.get(f"/{code}")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "https://example.com/page"


def test_shorten_rejects_bad_url(client):
    assert client.post("/shorten", json={"url": "not-a-url"}).status_code == 400
    assert client.post("/shorten", json={}).status_code == 400


def test_unknown_code_404(client):
    assert client.get("/nope404").status_code == 404
