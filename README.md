# MCP Operation Playbook

Catalog and quick-start guide for the **17 Model Context Protocol (MCP) servers** that power the SDN-Tech-Forum operations workbench. The servers expose a total of **24 MCP endpoints** to Cursor (one repo — `MCP-Suite` — bundles 7 HTTP servers behind a single docker-compose).

The repos live across two GitHub organisations:

- **`sdntechforum/`** — the team's primary org for SDN-Tech-Forum-owned servers and forks of community projects.
- **`CiscoDevNet/`** — three of our servers (`xdr-mcp`, `cisco-secure-access-mcp`, `catalyst-sdwan-mcp`) have been **donated** to Cisco DevNet for community adoption. We retain maintainer rights and continue to push commits directly to the canonical CiscoDevNet path. See [Donated repos](#donated-repos--ciscodevnet-community-adoption) below.

This repo is **a docs + tooling catalog only**. The actual MCP server source code lives in the individual repositories listed below. Use the helper scripts under [`scripts/`](./scripts) to clone, status, and update them in bulk.

---

## Layout on disk

All repositories live as siblings under `~/MCP/`:

```
~/MCP/
├── ACI_MCP/                          # GitHub: sdntechforum/ACI-MCP-Server
├── Intersight_MCP/                   # GitHub: sdntechforum/Intersight_MCP            (fork of jim-coyne/Intersight_MCP)
├── catalyst-sdwan-mcp/               # GitHub: CiscoDevNet/catalyst-sdwan-mcp-community  (donated to CiscoDevNet)
├── cisco-nd-mcp/                     # GitHub: sdntechforum/cisco-nd-mcp
├── cisco-scc-mcp/                    # GitHub: sdntechforum/cisco-scc-mcp
├── cisco-secure-access-mcp/          # GitHub: CiscoDevNet/mcp-secure-access-community   (donated to CiscoDevNet)
├── cml-mcp/                          # GitHub: sdntechforum/cml-mcp                   (fork of xorrkaz/cml-mcp)
├── fmc-mcp/                          # GitHub: sdntechforum/FMC-MCP
├── hyperfabric_MCP/                  # GitHub: sdntechforum/hyperfabric_MCP           (fork of jim-coyne/hyperfabric_MCP)
├── kali-mcp/                         # GitHub: sdntechforum/kali-mcp
├── mcp-cisco-support/                # GitHub: sdntechforum/cisco-support
├── meraki-magic-mcp/                 # GitHub: sdntechforum/meraki-magic-mcp          (fork of CiscoDevNet/meraki-magic-mcp-community)
├── network-mcp-docker-suite/         # GitHub: sdntechforum/MCP-Suite                 ← bundles 7 HTTP servers
├── nxos/                             # GitHub: sdntechforum/nxos-mcp
├── splunk-atl/                       # GitHub: sdntechforum/Splunk
├── vsphere-mcp/                      # GitHub: sdntechforum/vsphere-mcp
└── xdr-mcp/                          # GitHub: CiscoDevNet/xdr-mcp-community          (donated to CiscoDevNet)
```

Note the local-dir → GitHub-name divergence on several repos. The helper scripts in this catalog handle the mapping for you.

---

## Catalog by domain

### 1. Network fabric & SDN

| MCP key (in `mcp.json`) | Local dir | Repo | Transport | Lang | Notes |
|---|---|---|---|---|---|
| `aci` | `ACI_MCP/` | [`sdntechforum/ACI-MCP-Server`](https://github.com/sdntechforum/ACI-MCP-Server) | stdio | Python | Cisco ACI fabric inventory and policy reads |
| `cisco-nd` | `cisco-nd-mcp/` | [`sdntechforum/cisco-nd-mcp`](https://github.com/sdntechforum/cisco-nd-mcp) | stdio | Python | Nexus Dashboard 4.x / NDFC 12.x dual-mode (auto-detects unified vs legacy) |
| `catalyst-sdwan` | `catalyst-sdwan-mcp/` | [`CiscoDevNet/catalyst-sdwan-mcp-community`](https://github.com/CiscoDevNet/catalyst-sdwan-mcp-community) | stdio | Node | Catalyst SD-WAN (vManage) reads — **donated to CiscoDevNet** |
| `hyperfabric` | `hyperfabric_MCP/` | [`sdntechforum/hyperfabric_MCP`](https://github.com/sdntechforum/hyperfabric_MCP) | stdio | Node | Cisco Hyperfabric SaaS — fork of `jim-coyne/hyperfabric_MCP` |
| `Catalyst-Center-MCP-Server` | (in `MCP-Suite`) | [`sdntechforum/MCP-Suite`](https://github.com/sdntechforum/MCP-Suite) | http :8002 | Python | Catalyst Center / DNAC reads |
| `IOS-XE-MCP-Server` | (in `MCP-Suite`) | [`sdntechforum/MCP-Suite`](https://github.com/sdntechforum/MCP-Suite) | http :8003 | Python | IOS-XE switch / router CLI shim |
| `nxos` | `nxos/` | [`sdntechforum/nxos-mcp`](https://github.com/sdntechforum/nxos-mcp) | stdio | Python | NX-OS direct device access via NX-API |
| `CML-MCP-Server` | `cml-mcp/` | [`sdntechforum/cml-mcp`](https://github.com/sdntechforum/cml-mcp) | stdio | Python | Cisco Modeling Labs — fork of `xorrkaz/cml-mcp` |

### 2. Network ops & wireless

| MCP key | Local dir | Repo | Transport | Lang | Notes |
|---|---|---|---|---|---|
| `Meraki-MCP-Server` | (in `MCP-Suite`) | [`sdntechforum/MCP-Suite`](https://github.com/sdntechforum/MCP-Suite) | http :8000 | Python | Meraki Dashboard reads (in-suite) |
| `Meraki_Magic_MCP` | `meraki-magic-mcp/` | [`sdntechforum/meraki-magic-mcp`](https://github.com/sdntechforum/meraki-magic-mcp) | stdio | Python | Meraki Magic — fork of `CiscoDevNet/meraki-magic-mcp-community` |
| `NetBox-MCP-Server` | (in `MCP-Suite`) | [`sdntechforum/MCP-Suite`](https://github.com/sdntechforum/MCP-Suite) | http :8001 | Python | NetBox source-of-truth reads |
| `ThousandEyes-MCP-Server` | (in `MCP-Suite`) | [`sdntechforum/MCP-Suite`](https://github.com/sdntechforum/MCP-Suite) | http :8004 | Python | ThousandEyes test, agent, alert reads |

### 3. Identity, AAA, security policy

| MCP key | Local dir | Repo | Transport | Lang | Notes |
|---|---|---|---|---|---|
| `ISE-MCP-Server` | (in `MCP-Suite`) | [`sdntechforum/MCP-Suite`](https://github.com/sdntechforum/MCP-Suite) | http :8005 | Python | ISE network access reads |
| `fmc-mcp` | `fmc-mcp/` | [`sdntechforum/FMC-MCP`](https://github.com/sdntechforum/FMC-MCP) | http :8007 | Python | Multi-FMC (Firepower Management Center) profile-aware client |
| `cisco-secure-access` | `cisco-secure-access-mcp/` | [`CiscoDevNet/mcp-secure-access-community`](https://github.com/CiscoDevNet/mcp-secure-access-community) | stdio | Python | Cisco Secure Access (SSE) admin/policy reads — **donated to CiscoDevNet** |
| `cisco-scc` | `cisco-scc-mcp/` | [`sdntechforum/cisco-scc-mcp`](https://github.com/sdntechforum/cisco-scc-mcp) | stdio | Python | Security Cloud Control (Platform / Mesh-Policy / Firewall-Manager) |
| `cisco-xdr` | `xdr-mcp/` | [`CiscoDevNet/xdr-mcp-community`](https://github.com/CiscoDevNet/xdr-mcp-community) | stdio | Node | Cisco XDR investigation/incidents — **donated to CiscoDevNet** |

### 4. Compute, virtualization, infrastructure

| MCP key | Local dir | Repo | Transport | Lang | Notes |
|---|---|---|---|---|---|
| `intersight` | `Intersight_MCP/` | [`sdntechforum/Intersight_MCP`](https://github.com/sdntechforum/Intersight_MCP) | stdio | Node | Cisco Intersight — fork of `jim-coyne/Intersight_MCP` |
| `vsphere` | `vsphere-mcp/` | [`sdntechforum/vsphere-mcp`](https://github.com/sdntechforum/vsphere-mcp) | stdio | Python | VMware vSphere patch harness |

### 5. Telemetry, observability, support

| MCP key | Local dir | Repo | Transport | Lang | Notes |
|---|---|---|---|---|---|
| `Splunk-MCP-Server` | (in `MCP-Suite`) | [`sdntechforum/MCP-Suite`](https://github.com/sdntechforum/MCP-Suite) | http :8006 | Python | Generic Splunk reads (in-suite) |
| `splunk-atl` | `splunk-atl/` | [`sdntechforum/Splunk`](https://github.com/sdntechforum/Splunk) | http :8010 | Python | ATL-specific Splunk instance |
| `cisco-support` | `mcp-cisco-support/` | [`sdntechforum/cisco-support`](https://github.com/sdntechforum/cisco-support) | stdio | Node | Cisco Support APIs (cases, software, RMA, EoX) |
| `cisco-docs` | (none — remote SaaS) | _Cisco-hosted_ at `docs-ai-ext.cloudapps.cisco.com/mcp` | http (remote) | — | No repo. Endpoint maintained by Cisco. |

### 6. Pen-test / red-team

| MCP key | Local dir | Repo | Transport | Lang | Notes |
|---|---|---|---|---|---|
| `kali-linux` | `kali-mcp/` (source) | [`sdntechforum/kali-mcp`](https://github.com/sdntechforum/kali-mcp) | ssh-stdio | Python | Server source; deployed on a remote Kali box; invoked via `ssh kali mcp-server` |

---

## Quick start

### 1. Bootstrap your laptop with all 17 repos

```bash
mkdir -p ~/MCP && cd ~/MCP
git clone https://github.com/sdntechforum/MCP_Operation_Playbook.git
./MCP_Operation_Playbook/scripts/clone-all.sh
```

This drops all 17 repos as siblings under `~/MCP/`, using the right local-dir name for each (matching what `~/.cursor/mcp.json` expects).

### 2. Per-repo setup

Each repo has its own `INSTALL.md` / `README.md` covering language toolchain (Python/Node/uv/npm), `.env` configuration, and credentials. Read each one before bringing the server live in Cursor.

### 3. Wire Cursor

Reference servers from `~/.cursor/mcp.json`. A reference template is **not** included in this repo because each user's `mcp.json` will carry credentials inline (see [Security](#security--credential-hygiene)).

### 4. Day-2 ops — bulk operations

```bash
# Status across all 17 repos (which are dirty? which are behind origin?)
./scripts/status-all.sh

# Pull latest from origin (your fork) on every repo
./scripts/pull-all.sh

# For forks: pull latest from upstream and merge into your fork
./scripts/pull-all.sh --upstream
```

---

## Security & credential hygiene

> ⚠ **Do not commit `~/.cursor/mcp.json`.** Credentials for SaaS endpoints (e.g. XDR client ID/password, Cisco Docs API key) tend to land inline in `mcp.json` headers/env blocks. Treat that file as secret.

Recommended pattern per repo:

- **Python servers**: `.env` file at the repo root; loaded by the server at startup. `.env` MUST be in `.gitignore`. Commit a `.env.example` with placeholder values.
- **Node servers**: same pattern; the Cursor entry typically calls `node --env-file=/path/to/.env build/index.js`.
- **Docker servers** (e.g. `MCP-Suite`, `fmc-mcp`): pass secrets via `--env-file` and mount profile dirs read-only (`-v /path/profiles:/app/profiles:ro`).

If you discover a hardcoded secret in any repo or in your `mcp.json`:

1. Rotate the credential immediately.
2. Move it to an `.env` file outside the repo.
3. Update the Cursor entry to load via `--env-file` or `envFile`.
4. Verify `.env` is gitignored.

For switch / device configurations checked in for reference: redact every encrypted password (`type 3/5/7`), SNMPv3 localized auth/priv keys, AAA shared keys, and OSPF/BGP/IPsec authentication keys with `<REDACTED-...>` placeholders before committing. See [`cml-mcp`'s sanitized lab-config](https://github.com/sdntechforum/cml-mcp/tree/main/lab-config) for an example.

---

## Visibility map (forks vs origin-owned vs donated)

| Repo | Type | Canonical home | Upstream / notes |
|---|---|---|---|
| `cml-mcp` | fork | `sdntechforum/cml-mcp` | `xorrkaz/cml-mcp` |
| `meraki-magic-mcp` | fork | `sdntechforum/meraki-magic-mcp` | `CiscoDevNet/meraki-magic-mcp-community` |
| `hyperfabric_MCP` | fork | `sdntechforum/hyperfabric_MCP` | `jim-coyne/hyperfabric_MCP` |
| `Intersight_MCP` | fork | `sdntechforum/Intersight_MCP` | `jim-coyne/Intersight_MCP` |
| `xdr-mcp-community` | **donated** | `CiscoDevNet/xdr-mcp-community` | originally `sdntechforum/xdr-mcp` |
| `mcp-secure-access-community` | **donated** | `CiscoDevNet/mcp-secure-access-community` | originally `sdntechforum/Secure_Access` |
| `catalyst-sdwan-mcp-community` | **donated** | `CiscoDevNet/catalyst-sdwan-mcp-community` | originally `sdntechforum/catalyst-sdwan-mcp` |
| `ACI-MCP-Server` | origin | `sdntechforum/ACI-MCP-Server` | — |
| `cisco-support` | origin | `sdntechforum/cisco-support` | — |
| `FMC-MCP` | origin | `sdntechforum/FMC-MCP` | — |
| `nxos-mcp` | origin | `sdntechforum/nxos-mcp` | — |
| `kali-mcp` | origin | `sdntechforum/kali-mcp` | — |
| `Splunk` | origin | `sdntechforum/Splunk` | — |
| `cisco-scc-mcp` | origin | `sdntechforum/cisco-scc-mcp` | — |
| `vsphere-mcp` | origin | `sdntechforum/vsphere-mcp` | — |
| `cisco-nd-mcp` | origin | `sdntechforum/cisco-nd-mcp` | — |
| `MCP-Suite` | origin | `sdntechforum/MCP-Suite` | — |

For forks: `git pull upstream main` brings in upstream changes; `git push origin main` pushes to your fork.

For donated repos: see the next section.

---

## Donated repos — CiscoDevNet community adoption

Three of the servers in this catalog have been donated to **Cisco DevNet** for community adoption: `xdr-mcp`, `cisco-secure-access-mcp`, and `catalyst-sdwan-mcp`. They are now hosted at the canonical `CiscoDevNet/<name>-community` paths and SDN-Tech-Forum maintainers continue to push commits there directly (we have maintainer rights).

### What this means in practice

1. **Origin URL is on `CiscoDevNet`, not `sdntechforum`.** GitHub's repo-transfer mechanism does redirect the old `sdntechforum/<name>` URL to the new home, but **do not rely on the redirect** — update your local `origin` to point at the canonical CiscoDevNet path:

   ```bash
   # one-time fix-up if you cloned before the donation
   cd ~/MCP/xdr-mcp                 && git remote set-url origin https://github.com/CiscoDevNet/xdr-mcp-community.git
   cd ~/MCP/cisco-secure-access-mcp && git remote set-url origin https://github.com/CiscoDevNet/mcp-secure-access-community.git
   cd ~/MCP/catalyst-sdwan-mcp      && git remote set-url origin https://github.com/CiscoDevNet/catalyst-sdwan-mcp-community.git
   ```

2. **You may receive Cisco-driven commits** (license-header sweeps, security patches, community contributions) on `origin/main`. Pull them like any normal upstream change before pushing your own work:

   ```bash
   git pull --ff-only origin main      # absorb anything Cisco pushed
   # ... your work ...
   git push origin main
   ```

3. **Issues, PRs, and discussions move to CiscoDevNet.** Direct external contributors there for visibility.

4. **Local dir name does NOT change.** `~/MCP/xdr-mcp/`, `~/MCP/cisco-secure-access-mcp/`, and `~/MCP/catalyst-sdwan-mcp/` stay as-is so existing `mcp.json` entries keep working without touching anything.

5. **Helper scripts already handle this.** `scripts/clone-all.sh` clones donated repos directly from `CiscoDevNet/`. `scripts/status-all.sh` and `scripts/pull-all.sh` operate on the local `origin`, so they automatically follow the CiscoDevNet path once the repo is cloned (or once you've fixed up the URL with the snippet above).

### Why donate?

Cisco DevNet adoption gives the community easier discovery, an officially-blessed hosting location, and a path to formal Cisco support channels for users. SDN-Tech-Forum keeps maintainer authority while removing the perception that these are "just one team's" tools.

---

## Adding a new MCP server to the playbook

1. Create or fork the repo under `sdntechforum/`.
2. Clone it as a sibling under `~/MCP/`. Use the **GitHub repo name** as the local dir unless `mcp.json` requires otherwise.
3. Add the `mcp.json` entry on your laptop and verify it lights up green in Cursor.
4. Send a PR to **this** repo updating:
   - The "Catalog by domain" table for the right domain.
   - `scripts/clone-all.sh` (`REPOS` array — one line per `local-dir:github-name`).
   - The "Layout on disk" tree.

---

## License

MIT — this catalog repo only. Each individual MCP server repo carries its own license (mostly MIT, some Apache-2.0 inherited from upstream).
