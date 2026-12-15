"""REST API tests against JSONPlaceholder, a free public fake API.

Covers: status codes, response schema, filtering, negative cases,
create/update/delete behaviour and a basic response-time check.
"""
import pytest
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 10

pytestmark = pytest.mark.api


@pytest.fixture(scope="session")
def http():
    with requests.Session() as session:
        session.headers.update({"Accept": "application/json"})
        yield session


def test_get_single_post_returns_expected_schema(http):
    resp = http.get(f"{BASE_URL}/posts/1", timeout=TIMEOUT)
    assert resp.status_code == 200
    body = resp.json()
    assert set(body) == {"userId", "id", "title", "body"}
    assert body["id"] == 1
    assert isinstance(body["title"], str) and body["title"]


def test_get_all_posts_returns_100_items(http):
    resp = http.get(f"{BASE_URL}/posts", timeout=TIMEOUT)
    assert resp.status_code == 200
    assert len(resp.json()) == 100


def test_filter_posts_by_user_id(http):
    resp = http.get(f"{BASE_URL}/posts", params={"userId": 1}, timeout=TIMEOUT)
    assert resp.status_code == 200
    posts = resp.json()
    assert len(posts) == 10
    assert all(p["userId"] == 1 for p in posts)


def test_unknown_post_returns_404(http):
    resp = http.get(f"{BASE_URL}/posts/99999", timeout=TIMEOUT)
    assert resp.status_code == 404


def test_comments_for_post_belong_to_that_post(http):
    resp = http.get(f"{BASE_URL}/posts/1/comments", timeout=TIMEOUT)
    assert resp.status_code == 200
    comments = resp.json()
    assert comments, "expected at least one comment"
    assert all(c["postId"] == 1 for c in comments)
    assert all("@" in c["email"] for c in comments)


def test_create_post_echoes_payload_and_returns_201(http):
    payload = {"title": "qa portfolio", "body": "created by pytest", "userId": 7}
    resp = http.post(f"{BASE_URL}/posts", json=payload, timeout=TIMEOUT)
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == payload["title"]
    assert body["userId"] == payload["userId"]
    assert "id" in body  # the fake API does not persist, but assigns an id


def test_update_post_with_put(http):
    payload = {"id": 1, "title": "updated", "body": "updated body", "userId": 1}
    resp = http.put(f"{BASE_URL}/posts/1", json=payload, timeout=TIMEOUT)
    assert resp.status_code == 200
    assert resp.json()["title"] == "updated"


def test_delete_post(http):
    resp = http.delete(f"{BASE_URL}/posts/1", timeout=TIMEOUT)
    assert resp.status_code == 200


def test_response_time_is_reasonable(http):
    resp = http.get(f"{BASE_URL}/posts/1", timeout=TIMEOUT)
    assert resp.elapsed.total_seconds() < 3
