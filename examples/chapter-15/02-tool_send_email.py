# tool_send_email.py: secret stays inside the wrapper
import os
import httpx
from vault_secrets import VaultSecretClient

VAULT = VaultSecretClient(
    vault_addr=os.environ["VAULT_ADDR"],
    role_name="agent-runtime",
    default_ttl_seconds=120,
)

def send_email(*, to: str, subject: str, body: str, claims: dict) -> dict:
    # Secret is fetched at call time, used immediately, never logged.
    api_key = VAULT.get(path="agents/sanctions/email", key="sendgrid_api_key")
    response = httpx.post(
        "https://api.sendgrid.com/v3/mail/send",
        json={
            "personalizations": [{"to": [{"email": to}]}],
            "from": {"email": "compliance@bank.example"},
            "subject": subject,
            "content": [{"type": "text/plain", "value": body}],
        },
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=5.0,
    )
    response.raise_for_status()
    # Return a sanitised result. No headers, no key echoed back.
    return {"status": "sent", "to": to, "message_id": response.headers.get("X-Message-Id")}
