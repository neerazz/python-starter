from datetime import UTC, datetime, timedelta

import httpx
import jwt
import pytest

from tests.mock_api import (
    DEFAULT_AUDIENCE,
    DEFAULT_ISSUER,
    DEFAULT_SECRET,
    create_jwt_mock_api,
)


def mint_token(
    *,
    sub: str = "user_a",
    role: str = "admin",
    issuer: str = DEFAULT_ISSUER,
    audience: str = DEFAULT_AUDIENCE,
    secret: str = DEFAULT_SECRET,
    expires_in_seconds: int = 300,
) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": sub,
        "role": role,
        "iss": issuer,
        "aud": audience,
        "iat": now,
        "exp": now + timedelta(seconds=expires_in_seconds),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


@pytest.fixture
def mock_api_client() -> httpx.Client:
    with httpx.Client(
        base_url="https://api.example.com",
        transport=create_jwt_mock_api(),
    ) as client:
        yield client


def test_valid_token_a_succeeds(mock_api_client: httpx.Client) -> None:
    token_a = mint_token(sub="user_a", role="admin")
    response = mock_api_client.get(
        "/profile",
        headers={"Authorization": f"Bearer {token_a}"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "user": "user_a",
        "role": "admin",
        "issuer": DEFAULT_ISSUER,
    }


@pytest.mark.parametrize(
    ("token_kwargs", "expected_error"),
    [
        ({"issuer": "https://rogue-issuer.example.com"}, "invalid_issuer"),
        ({"audience": "some-other-service"}, "invalid_audience"),
        ({"expires_in_seconds": -60}, "token_expired"),
        ({"secret": "wrong-signing-secret-key-32-bytes-min"}, "invalid_signature"),
    ],
    ids=["wrong_issuer", "wrong_audience", "expired_token", "wrong_signature"],
)
def test_invalid_jwt_rejected_by_mock_api(
    mock_api_client: httpx.Client,
    token_kwargs: dict,
    expected_error: str,
) -> None:
    token = mint_token(**token_kwargs)
    response = mock_api_client.get(
        "/profile",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json() == {"error": expected_error}


def test_missing_jwt_rejected_by_mock_api(mock_api_client: httpx.Client) -> None:
    response = mock_api_client.get("/profile")

    assert response.status_code == 401
    assert response.json() == {"error": "missing_token"}
