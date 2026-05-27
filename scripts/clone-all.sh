#!/usr/bin/env bash
# clone-all.sh — clone every MCP server repo into ~/MCP/
#
# Each line in REPOS maps:    local-dir-name : repo-spec [: upstream-owner/upstream-repo]
#
# repo-spec is one of:
#   - bare repo name           ->  cloned from sdntechforum/<repo>
#                                  (e.g. "FMC-MCP")
#   - explicit "owner/repo"    ->  cloned from that exact path
#                                  (e.g. "CiscoDevNet/xdr-mcp-community")
#
# Local-dir-name MUST match what your ~/.cursor/mcp.json expects, because the
# MCP entries reference absolute paths on disk. The repo-spec is what
# `git clone` needs to fetch the source.
#
# For repos that are forks of an upstream, the script also adds an `upstream`
# remote pointing at the original maintainer's repo, so you can absorb upstream
# updates with `git pull upstream main`.

set -euo pipefail

MCP_ROOT="${MCP_ROOT:-$HOME/MCP}"
GITHUB_BASE="https://github.com"
DEFAULT_OWNER="sdntechforum"

# Format: "local-dir:repo-spec[:upstream-owner/upstream-repo]"
REPOS=(
  # standalone — origin-owned by sdntechforum
  "ACI_MCP:ACI-MCP-Server"
  "cisco-nd-mcp:cisco-nd-mcp"
  "cisco-scc-mcp:cisco-scc-mcp"
  "fmc-mcp:FMC-MCP"
  "kali-mcp:kali-mcp"
  "mcp-cisco-support:cisco-support"
  "nxos:nxos-mcp"
  "splunk-atl:Splunk"
  "vsphere-mcp:vsphere-mcp"
  "network-mcp-docker-suite:MCP-Suite"

  # donated to CiscoDevNet — cloned directly from the canonical community path
  # SDN-Tech-Forum maintainers retain push rights at these locations.
  "xdr-mcp:CiscoDevNet/xdr-mcp-community"
  "cisco-secure-access-mcp:CiscoDevNet/mcp-secure-access-community"
  "catalyst-sdwan-mcp:CiscoDevNet/catalyst-sdwan-mcp-community"

  # forks — keep an upstream remote so you can pull updates
  "cml-mcp:cml-mcp:xorrkaz/cml-mcp"
  "meraki-magic-mcp:meraki-magic-mcp:CiscoDevNet/meraki-magic-mcp-community"
  "hyperfabric_MCP:hyperfabric_MCP:jim-coyne/hyperfabric_MCP"
  "Intersight_MCP:Intersight_MCP:jim-coyne/Intersight_MCP"
)

bold()  { printf "\033[1m%s\033[0m\n" "$*"; }
green() { printf "\033[32m%s\033[0m\n" "$*"; }
yellow(){ printf "\033[33m%s\033[0m\n" "$*"; }
red()   { printf "\033[31m%s\033[0m\n" "$*"; }

mkdir -p "$MCP_ROOT"

bold "MCP_ROOT = $MCP_ROOT"
echo "Will clone ${#REPOS[@]} repositories."
echo

cloned=0
skipped=0
failed=0

for entry in "${REPOS[@]}"; do
  IFS=':' read -r local_dir repo_spec upstream <<< "$entry"
  target="$MCP_ROOT/$local_dir"

  # repo_spec is either "owner/repo" or just "repo" (defaulting to sdntechforum).
  if [[ "$repo_spec" == */* ]]; then
    url="$GITHUB_BASE/$repo_spec.git"
    display_repo="$repo_spec"
  else
    url="$GITHUB_BASE/$DEFAULT_OWNER/$repo_spec.git"
    display_repo="$DEFAULT_OWNER/$repo_spec"
  fi

  bold "── $local_dir  (← $display_repo)"

  if [[ -d "$target/.git" ]]; then
    yellow "   already cloned at $target — skipping"
    skipped=$((skipped + 1))
  else
    if git clone "$url" "$target"; then
      green "   ✓ cloned to $target"
      cloned=$((cloned + 1))
    else
      red "   ✗ clone failed for $url"
      failed=$((failed + 1))
      continue
    fi
  fi

  if [[ -n "${upstream:-}" ]]; then
    if git -C "$target" remote get-url upstream >/dev/null 2>&1; then
      yellow "   upstream already configured — skipping"
    else
      git -C "$target" remote add upstream "https://github.com/$upstream.git"
      green "   ✓ added upstream → $upstream"
    fi
  fi
  echo
done

bold "── summary"
echo "   cloned: $cloned"
echo "   skipped (already present): $skipped"
echo "   failed: $failed"

if [[ "$failed" -gt 0 ]]; then
  exit 1
fi
