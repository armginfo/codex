# mcp_mtls_client.py: mutual TLS to a remote MCP server
import ssl
import httpx
from pathlib import Path

def make_mcp_client(*, cert_dir: Path, server_name: str) -> httpx.Client:
    context = ssl.create_default_context(
        cafile=str(cert_dir / "internal-ca.crt"),
    )
    # Client certificate proves the agent runtime's workload identity.
    context.load_cert_chain(
        certfile=str(cert_dir / "agent-runtime.crt"),
        keyfile=str(cert_dir / "agent-runtime.key"),
    )
    # Hostname verification binds the certificate SAN to the HTTPS base URL.
    context.check_hostname = True
    return httpx.Client(
        base_url=f"https://{server_name}",
        verify=context,
        timeout=5.0,
        headers={"User-Agent": f"agent-runtime/v3.2.1 mcp-client"},
    )
