#!/usr/bin/env bash
# status-all.sh — quick health check across every MCP server repo.
#
# Reports per repo:
#   - branch
#   - HEAD short-sha
#   - dirty file count
#   - ahead/behind vs origin/<branch>
#   - ahead/behind vs upstream/<branch>  (only for forks)

set -euo pipefail

MCP_ROOT="${MCP_ROOT:-$HOME/MCP}"

REPOS=(
  ACI_MCP catalyst-sdwan-mcp cisco-nd-mcp cisco-scc-mcp cisco-secure-access-mcp
  cml-mcp fmc-mcp hyperfabric_MCP Intersight_MCP kali-mcp mcp-cisco-support
  meraki-magic-mcp network-mcp-docker-suite nxos splunk-atl vsphere-mcp xdr-mcp
)

red()    { printf "\033[31m%s\033[0m" "$*"; }
yellow() { printf "\033[33m%s\033[0m" "$*"; }
green()  { printf "\033[32m%s\033[0m" "$*"; }
dim()    { printf "\033[2m%s\033[0m" "$*"; }

printf "%-30s %-8s %-9s %-6s %-15s %-15s\n" \
  "REPO" "BRANCH" "HEAD" "DIRTY" "vs ORIGIN" "vs UPSTREAM"
printf "%-30s %-8s %-9s %-6s %-15s %-15s\n" \
  "------------------------------" "--------" "---------" "------" "---------------" "---------------"

for repo in "${REPOS[@]}"; do
  full="$MCP_ROOT/$repo"
  if [[ ! -d "$full" ]]; then
    printf "%-30s %s\n" "$repo" "$(red 'MISSING')"
    continue
  fi
  if [[ ! -d "$full/.git" ]]; then
    printf "%-30s %s\n" "$repo" "$(yellow 'NO-GIT')"
    continue
  fi

  branch=$(git -C "$full" branch --show-current 2>/dev/null || echo "?")
  head=$(git -C "$full" rev-parse --short HEAD 2>/dev/null || echo "?")
  dirty=$(git -C "$full" status --porcelain 2>/dev/null | wc -l | tr -d ' ')

  origin_str="-"
  if git -C "$full" rev-parse --verify "origin/$branch" >/dev/null 2>&1; then
    ahead=$(git -C "$full" rev-list --count "origin/$branch..HEAD" 2>/dev/null)
    behind=$(git -C "$full" rev-list --count "HEAD..origin/$branch" 2>/dev/null)
    if [[ "$ahead" == 0 && "$behind" == 0 ]]; then
      origin_str=$(green "in sync")
    else
      origin_str="+${ahead} -${behind}"
    fi
  fi

  upstream_str="-"
  if git -C "$full" remote get-url upstream >/dev/null 2>&1; then
    if git -C "$full" rev-parse --verify "upstream/$branch" >/dev/null 2>&1; then
      ahead_u=$(git -C "$full" rev-list --count "upstream/$branch..HEAD" 2>/dev/null)
      behind_u=$(git -C "$full" rev-list --count "HEAD..upstream/$branch" 2>/dev/null)
      upstream_str="+${ahead_u} -${behind_u}"
    else
      upstream_str=$(dim "(not fetched)")
    fi
  fi

  if [[ "$dirty" -gt 0 ]]; then
    dirty_disp=$(yellow "$dirty")
  else
    dirty_disp="$dirty"
  fi

  printf "%-30s %-8s %-9s %-6s %-15b %-15b\n" \
    "$repo" "$branch" "$head" "$dirty_disp" "$origin_str" "$upstream_str"
done

echo
echo "Legend:  +N -M = N ahead of remote, M behind remote.  '-' = no such remote."
