# delegation_client.py: request a delegated token via RFC 8693 token exchange
import httpx

TOKEN_EXCHANGE_URL = "https://auth.example.com/oauth2/token"

def exchange_for_obo_token(
    *,
    user_access_token: str,
    agent_actor_token: str,
    agent_client_id: str,
    agent_client_secret: str,
    target_audience: str,
    scopes: list[str],
) -> dict:
    body = {
        "grant_type": "urn:ietf:params:oauth:grant-type:token-exchange",
        "subject_token": user_access_token,
        "subject_token_type": "urn:ietf:params:oauth:token-type:access_token",
        "actor_token": agent_actor_token,
        "actor_token_type": "urn:ietf:params:oauth:token-type:jwt",
        "audience": target_audience,
        "scope": " ".join(scopes),
    }
    response = httpx.post(
        TOKEN_EXCHANGE_URL,
        data=body,
        auth=(agent_client_id, agent_client_secret),
        timeout=2.0,
    )
    response.raise_for_status()
    payload = response.json()
    # Expected payload includes access_token, expires_in, issued_token_type
    return payload
