# mcp_server_sigverify.py: verify a downloaded MCP server before launch
import hashlib
import json
import subprocess
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature

class ServerSignatureError(Exception):
    pass

def verify_server_artifact(
    artifact_path: Path,
    signature_path: Path,
    manifest_path: Path,
    public_key_pem: bytes,
    expected_publisher: str,
) -> None:
    public_key = serialization.load_pem_public_key(public_key_pem)
    if not isinstance(public_key, ed25519.Ed25519PublicKey):
        raise ServerSignatureError("publisher key is not Ed25519")

    artifact_bytes = artifact_path.read_bytes()
    manifest_bytes = manifest_path.read_bytes()
    signature_bytes = signature_path.read_bytes()

    # 1. Verify one canonical release envelope that binds the artifact,
    # manifest, and publisher identity together.
    envelope = {
        "artifact_sha256": hashlib.sha256(artifact_bytes).hexdigest(),
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "publisher": expected_publisher,
    }
    signed_bytes = json.dumps(
        envelope, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    try:
        public_key.verify(signature_bytes, signed_bytes)
    except InvalidSignature as exc:
        raise ServerSignatureError("signature verification failed") from exc

    # 2. The manifest is authenticated by its digest in the signed envelope.
    manifest = json.loads(manifest_bytes)
    if manifest.get("publisher") != expected_publisher:
        raise ServerSignatureError(
            f"publisher mismatch: {manifest.get('publisher')} != {expected_publisher}"
        )

    # 3. SBOM scan for high-severity findings.
    sbom_result = subprocess.run(
        ["grype", str(artifact_path), "--fail-on", "high", "--quiet"],
        capture_output=True,
    )
    if sbom_result.returncode != 0:
        raise ServerSignatureError(
            f"vulnerability scan failed: {sbom_result.stdout.decode()}"
        )
