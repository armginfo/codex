#!/usr/bin/env bash
# pull-all.sh — fast-forward pull every MCP server repo from origin (default)
#               or from upstream when --upstream is passed.
#
# Behavior:
#   - skips repos with a dirty working tree (commit/stash first)
#   - default: `git pull --ff-only origin <current-branch>`
#   - with --upstream: `git pull --ff-only upstream <current-branch>` for forks only
#   - never auto-merges, never auto-rebases
#
# Usage:
#   ./pull-all.sh              # pull every repo from origin
#   ./pull-all.sh --upstream   # pull every fork from its upstream

set -euo pipefail

MCP_ROOT="${MCP_ROOT:-$HOME/MCP}"
MODE="origin"

case "${1:-}" in
  --upstream) MODE="upstream" ;;
  --help|-h)
    sed -n '/^# /,/^$/p' "$0" | sed 's/^# //'
    exit 0
    ;;
  "") ;;
  *)
    echo "Unknown option: $1" >&2
    exit 2
    ;;
esac

REPOS=(
  ACI_MCP catalyst-sdwan-mcp cisco-nd-mcp cisco-scc-mcp cisco-secure-access-mcp
  cml-mcp fmc-mcp hyperfabric_MCP Intersight_MCP kali-mcp mcp-cisco-support
  meraki-magic-mcp network-mcp-docker-suite nxos splunk-atl vsphere-mcp xdr-mcp
)

red()    { printf "\033[31m%s\033[0m" "$*"; }
yellow() { printf "\033[33m%s\033[0m" "$*"; }
green()  { printf "\033[32m%s\033[0m" "$*"; }
bold()   { printf "\033[1m%s\033[0m\n" "$*"; }

bold "Pull mode: $MODE"
echo

ok=0
skipped=0
no_remote=0
dirty_skip=0
non_ff=0

for repo in "${REPOS[@]}"; do
  full="$MCP_ROOT/$repo"
  bold "── $repo"

  if [[ ! -d "$full/.git" ]]; then
    yellow "   $(yellow 'no .git, skipping')"
    skipped=$((skipped + 1))
    echo
    continue
  fi

  branch=$(git -C "$full" branch --show-current)
  dirty=$(git -C "$full" status --porcelain | wc -l | tr -d ' ')

  if [[ "$dirty" -gt 0 ]]; then
    yellow "   $(yellow "$dirty file(s) dirty — commit/stash first, skipping")"
    dirty_skip=$((dirty_skip + 1))
    echo
    continue
  fi

  if ! git -C "$full" remote get-url "$MODE" >/dev/null 2>&1; then
    yellow "   $(yellow "no '$MODE' remote — skipping")"
    no_remote=$((no_remote + 1))
    echo
    continue
  fi

  echo "   git pull --ff-only $MODE $branch"
  if git -C "$full" pull --ff-only "$MODE" "$branch" 2>&1 | sed 's/^/      /'; then
    green "   ✓ pulled"
    ok=$((ok + 1))
  else
    red "   ✗ non-fast-forward (resolve manually)"
    non_ff=$((non_ff + 1))
  fi
  echo
done

echo
bold "── summary"
echo "   pulled cleanly:  $ok"
echo "   no .git:         $skipped"
echo "   no '$MODE' remote: $no_remote"
echo "   dirty (skipped): $dirty_skip"
echo "   non-fast-forward: $non_ff"

if [[ "$non_ff" -gt 0 || "$dirty_skip" -gt 0 ]]; then
  exit 1
fi
