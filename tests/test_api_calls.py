import json
from unittest.mock import MagicMock, patch

import httpx
import pytest


def test_api_get_with_mock_transport() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url == httpx.URL("https://api.example.com/health")
        return httpx.Response(200, json={"status": "ok"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        response = client.get("https://api.example.com/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_api_call_with_unittest_mock() -> None:
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"id": 42, "name": "widget"}

    with patch("bootstrap.http_client.get", return_value=mock_response) as mock_get:
        from bootstrap import http_client

        response = http_client.get("https://api.example.com/items/42")

    mock_get.assert_called_once_with("https://api.example.com/items/42")
    assert response.status_code == 200
    assert response.json() == {"id": 42, "name": "widget"}


@pytest.mark.parametrize(
    ("status_code", "body"),
    [
        (400, {"error": "bad request"}),
        (404, {"error": "not found"}),
        (503, {"error": "service unavailable"}),
    ],
    ids=["400_bad_request", "404_not_found", "503_service_unavailable"],
)
def test_api_http_error_statuses_raise(status_code: int, body: dict) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, json=body)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        response = client.get("https://api.example.com/health")
        with pytest.raises(httpx.HTTPStatusError):
            response.raise_for_status()


def test_api_timeout_failure() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("request timed out", request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(httpx.TimeoutException):
            client.get("https://api.example.com/slow")


def test_api_connection_failure() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(httpx.ConnectError):
            client.get("https://api.example.com/down")


def test_api_malformed_json_failure() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=b"not-valid-json")

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        response = client.get("https://api.example.com/broken")
        with pytest.raises(json.JSONDecodeError):
            response.json()
