# mcp_token_verifier.py: validates an OBO token at the MCP server
import time
import jwt   # PyJWT
from jwt import PyJWKClient

_JWKS = PyJWKClient("https://auth.example.com/.well-known/jwks.json")
EXPECTED_ISS = "https://auth.example.com/"

class TokenError(Exception):
    pass

def verify_obo_token(
    token: str,
    expected_audience: str,
    required_scope: str,
) -> dict:
    signing_key = _JWKS.get_signing_key_from_jwt(token).key
    try:
        claims = jwt.decode(
            token,
            signing_key,
            algorithms=["ES256", "RS256"],
            audience=expected_audience,
            issuer=EXPECTED_ISS,
            options={"require": ["exp", "iat", "sub", "act", "scope"]},
        )
    except jwt.InvalidTokenError as exc:
        raise TokenError(f"token invalid: {exc}") from exc

    # Scope check is the authorisation gate.
    granted = set(claims.get("scope", "").split())
    if required_scope not in granted:
        raise TokenError(
            f"scope {required_scope} not granted; granted={granted}"
        )

    # The act claim must be present. A token without an actor is a user token,
    # not a delegated token, and must not be accepted by an MCP server.
    actor = claims.get("act") or {}
    if "sub" not in actor:
        raise TokenError("missing actor claim")

    # Defensive freshness check beyond the JWT exp.
    if int(claims["iat"]) < time.time() - 900:
        raise TokenError("token issued too long ago")

    return claims
