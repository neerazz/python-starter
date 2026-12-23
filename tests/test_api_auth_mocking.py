import httpx
import pytest

from bootstrap import create_http_client

USERS_BY_TOKEN = {
    "token-user-a": {"user_id": "user_a", "role": "admin"},
    "token-user-b": {"user_id": "user_b", "role": "viewer"},
}


def make_authed_mock_transport() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        auth_header = request.headers.get("Authorization", "")
        token = auth_header.removeprefix("Bearer ").strip()
        user = USERS_BY_TOKEN.get(token)

        if not auth_header.startswith("Bearer ") or user is None:
            return httpx.Response(401, json={"error": "unauthorized"})

        if request.url.path == "/me":
            return httpx.Response(200, json=user)

        if request.url.path == "/admin":
            if user["role"] != "admin":
                return httpx.Response(403, json={"error": "forbidden"})
            return httpx.Response(200, json={"secret": "admin-data", "actor": user["user_id"]})

        return httpx.Response(404, json={"error": "not found"})

    return httpx.MockTransport(handler)


@pytest.mark.parametrize(
    ("token", "expected_status", "expected_user"),
    [
        ("token-user-a", 200, "user_a"),
        ("token-user-b", 200, "user_b"),
        ("bad-token", 401, None),
        (None, 401, None),
    ],
    ids=["as_user_a", "as_user_b", "invalid_token", "missing_token"],
)
def test_api_call_as_specific_user(
    token: str | None,
    expected_status: int,
    expected_user: str | None,
) -> None:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    with httpx.Client(
        base_url="https://api.example.com",
        headers=headers,
        transport=make_authed_mock_transport(),
    ) as client:
        response = client.get("/me")

    assert response.status_code == expected_status
    if expected_user is not None:
        assert response.json()["user_id"] == expected_user


@pytest.mark.parametrize(
    ("token", "expected_status"),
    [
        ("token-user-a", 200),
        ("token-user-b", 403),
    ],
    ids=["admin_user_a_allowed", "viewer_user_b_forbidden"],
)
def test_role_based_endpoint_auth(token: str, expected_status: int) -> None:
    with httpx.Client(
        base_url="https://api.example.com",
        headers={"Authorization": f"Bearer {token}"},
        transport=make_authed_mock_transport(),
    ) as client:
        response = client.get("/admin")

    assert response.status_code == expected_status


def test_bootstrap_client_uses_env_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("API_BASE_URL", "https://api.example.com")
    monkeypatch.setenv("API_KEY", "token-user-a")

    client = create_http_client()
    try:
        assert client.headers["Authorization"] == "Bearer token-user-a"
        assert str(client.base_url) == "https://api.example.com"
    finally:
        client.close()
