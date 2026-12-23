import httpx
import jwt

DEFAULT_SECRET = "test-jwt-secret-key-32-bytes-minimum"
DEFAULT_ISSUER = "https://auth.example.com"
DEFAULT_AUDIENCE = "python-starter-api"


def create_jwt_mock_api(
    secret: str = DEFAULT_SECRET,
    expected_issuer: str = DEFAULT_ISSUER,
    expected_audience: str = DEFAULT_AUDIENCE,
) -> httpx.MockTransport:
    """In-memory mock API that validates Bearer JWTs on every request."""

    def handler(request: httpx.Request) -> httpx.Response:
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return httpx.Response(401, json={"error": "missing_token"})

        token = auth_header.removeprefix("Bearer ").strip()
        try:
            claims = jwt.decode(
                token,
                secret,
                algorithms=["HS256"],
                issuer=expected_issuer,
                audience=expected_audience,
            )
        except jwt.ExpiredSignatureError:
            return httpx.Response(401, json={"error": "token_expired"})
        except jwt.InvalidIssuerError:
            return httpx.Response(401, json={"error": "invalid_issuer"})
        except jwt.InvalidAudienceError:
            return httpx.Response(401, json={"error": "invalid_audience"})
        except jwt.InvalidSignatureError:
            return httpx.Response(401, json={"error": "invalid_signature"})
        except jwt.InvalidTokenError:
            return httpx.Response(401, json={"error": "invalid_token"})

        if request.url.path == "/profile":
            return httpx.Response(
                200,
                json={
                    "user": claims["sub"],
                    "role": claims.get("role", "viewer"),
                    "issuer": claims["iss"],
                },
            )

        return httpx.Response(404, json={"error": "not_found"})

    return httpx.MockTransport(handler)
