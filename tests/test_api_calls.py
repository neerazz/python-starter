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


def test_api_error_raises_for_status() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, json={"error": "service unavailable"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        response = client.get("https://api.example.com/health")
        with pytest.raises(httpx.HTTPStatusError):
            response.raise_for_status()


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
