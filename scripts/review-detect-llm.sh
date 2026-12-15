#!/usr/bin/env bash
#
# review-detect-llm.sh — Ask DeepSeek whether a GitHub PR looks LLM-generated.
#
# Uses only: curl, jq, git (for repo inference), and the public GitHub REST API.
# No `gh` CLI required.
#
# Required env:
#   DEEPSEEK_API_KEY        DeepSeek API key
#
# Optional env:
#   GITHUB_TOKEN            GitHub token (recommended; required for private repos)
#
# Usage:
#   DEEPSEEK_API_KEY=sk-... ./review-detect-llm.sh <PR_NUMBER> --repo OWNER/REPO [options]
#
# Output:
#   stdout  -> JSON verdict: {"llm_generated": true|false, "confidence": 0..1, "reason": "..."}
#   stderr  -> human-readable progress + summary
#   Additionally, if $GITHUB_OUTPUT is set (e.g. in GitHub Actions), the
#   fields llm_generated / confidence / reason are appended there.
#
set -euo pipefail

DEEPSEEK_API_URL="https://api.deepseek.com/chat/completions"
GITHUB_API_URL="https://api.github.com"
MAX_DIFF_CHARS=50000

# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
REPO=""
PR_NUMBER=""
MODEL="deepseek-v4-pro"
RAW=0

usage() {
  cat <<'EOF'
review-detect-llm.sh — Ask DeepSeek whether a GitHub PR looks LLM-generated.

Usage:
  DEEPSEEK_API_KEY=sk-... ./review-detect-llm.sh <PR_NUMBER> --repo OWNER/REPO [options]

Required env:
  DEEPSEEK_API_KEY        DeepSeek API key

Optional env:
  GITHUB_TOKEN            GitHub token (recommended; needed for private repos)

Arguments:
  PR_NUMBER               Pull request number (or use --pr)

Options:
  -p, --pr NUMBER         Pull request number
  -r, --repo OWNER/REPO   Repo (default: inferred from git remote)
  -m, --model NAME        DeepSeek model (default: deepseek-chat)
      --raw               Print the raw DeepSeek HTTP response (debug)
  -h, --help              Show this help

Output:
  stdout : {"llm_generated": bool, "confidence": number, "reason": string}
  stderr : human-readable progress and summary

Examples:
  DEEPSEEK_API_KEY=... ./review-detect-llm.sh --pr 504 --repo O-X-L/ansible-opnsense
  DEEPSEEK_API_KEY=... ./review-detect-llm.sh 504  # repo inferred from git remote
EOF
  exit "${1:-0}"
}

die() { echo "ERROR: $*" >&2; exit 1; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    -p|--pr)     PR_NUMBER="${2:-}"; shift 2 ;;
    -r|--repo)   REPO="${2:-}";      shift 2 ;;
    -m|--model)  MODEL="${2:-}";     shift 2 ;;
    --raw)       RAW=1;              shift   ;;
    -h|--help)   usage 0 ;;
    --)          shift; break ;;
    -*)          echo "Unknown option: $1" >&2; usage 1 ;;
    *)
      if [[ -z "$PR_NUMBER" ]]; then
        PR_NUMBER="$1"
      else
        echo "Unexpected argument: $1" >&2; usage 1
      fi
      shift
      ;;
  esac
done

# ---------------------------------------------------------------------------
# Validate
# ---------------------------------------------------------------------------
[[ -n "${DEEPSEEK_API_KEY:-}" ]] || die "DEEPSEEK_API_KEY is not set"
[[ -n "$PR_NUMBER"            ]] || die "PR number required (positional arg or --pr)"
for bin in jq curl; do
  command -v "$bin" >/dev/null 2>&1 || die "'$bin' is required"
done

# Infer repo from git remote if not provided
if [[ -z "$REPO" ]]; then
  remote_url=$(git config --get remote.origin.url 2>/dev/null || true)
  if [[ -n "$remote_url" ]]; then
    REPO=$(printf '%s' "$remote_url" \
      | sed -E 's#^.*github\.com[:/]##; s#\.git$##')
  fi
fi
[[ -n "$REPO" ]] || die "Could not determine repo; pass --repo OWNER/REPO"

if [[ -z "${GITHUB_TOKEN:-}" ]]; then
  echo "WARN: GITHUB_TOKEN not set; unauthenticated GitHub API (60 req/h, private repos will fail)" >&2
fi

echo "==> PR #$PR_NUMBER in $REPO" >&2

# ---------------------------------------------------------------------------
# Fetch PR data via GitHub REST API
# ---------------------------------------------------------------------------
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

gh_get() {
  # gh_get <url> <accept-header> <output-file>
  if [[ -n "${GITHUB_TOKEN:-}" ]]; then
    curl -sSf \
      -H "Authorization: Bearer $GITHUB_TOKEN" \
      -H "Accept: $2" \
      -H "X-GitHub-Api-Version: 2022-11-28" \
      "$1" > "$3"
  else
    curl -sSf \
      -H "Accept: $2" \
      -H "X-GitHub-Api-Version: 2022-11-28" \
      "$1" > "$3"
  fi
}

gh_get "$GITHUB_API_URL/repos/$REPO/pulls/$PR_NUMBER" \
       "application/vnd.github+json" \
       "$TMP/pr.json"

gh_get "$GITHUB_API_URL/repos/$REPO/pulls/$PR_NUMBER/commits?per_page=100" \
       "application/vnd.github+json" \
       "$TMP/commits.json"

gh_get "$GITHUB_API_URL/repos/$REPO/pulls/$PR_NUMBER" \
       "application/vnd.github.v3.diff" \
       "$TMP/diff.txt"

# Truncate very large diffs to fit DeepSeek's context window
if [[ $(wc -c < "$TMP/diff.txt") -gt $MAX_DIFF_CHARS ]]; then
  head -c "$MAX_DIFF_CHARS" "$TMP/diff.txt" > "$TMP/diff.trunc.txt"
  printf '\n\n... [diff truncated] ...\n' >> "$TMP/diff.trunc.txt"
  mv "$TMP/diff.trunc.txt" "$TMP/diff.txt"
fi

TITLE=$(jq -r '.title // ""'        "$TMP/pr.json")
BODY=$( jq -r '.body  // ""'        "$TMP/pr.json")
AUTHOR=$(jq -r '.user.login // "unknown"' "$TMP/pr.json")

COMMITS=$(jq -r '
  .[]? |
    "----- " + (.sha[0:8]) + " by "
    + ((.author.login) // "unknown") + " -----\n"
    + (.commit.message // "") + "\n"
' "$TMP/commits.json")

echo "==> title:   $TITLE" >&2
echo "==> author:  $AUTHOR" >&2
echo "==> commits: $(jq 'length' "$TMP/commits.json")" >&2
echo "==> diff:    $(wc -c < "$TMP/diff.txt") bytes" >&2

# ---------------------------------------------------------------------------
# Build DeepSeek request
# ---------------------------------------------------------------------------
PROMPT=$(jq -n \
  --arg title   "$TITLE" \
  --arg body    "$BODY" \
  --arg author  "$AUTHOR" \
  --arg commits "$COMMITS" \
  --arg diff    "$(cat "$TMP/diff.txt")" \
  '"Analyze whether the following Pull Request was generated by an LLM agent (e.g. ChatGPT, Claude, GitHub Copilot, DeepSeek, Devin, Cursor) rather than written by a human.

Consider:
- Commit message style (generic, overly formal, emoji-heavy, etc.)
- PR title / body tone
- Code style, comments, and structure
- Diff patterns (large boilerplate, repetitive code, etc.)
- PR body has many lines, is structured in multiple sections and contains detailed information like explaining tests

Return a JSON object with exactly these fields:
- llm_generated: boolean (true if you believe it is LLM-generated)
- confidence: number between 0 and 1
- reason: short explanation

PR Author: \($author)
PR Title:
\($title)

PR Body:
\($body)

Commit Messages:
\($commits)

Diff:
\($diff)"')

PAYLOAD=$(jq -n \
  --arg model  "$MODEL" \
  --arg prompt "$PROMPT" \
  '{
    model: $model,
    messages: [
      {role: "system", content: "You are an expert code reviewer. Respond ONLY with a valid JSON object."},
      {role: "user",   content: $prompt}
    ],
    response_format: {type: "json_object"},
    temperature: 0.1
  }')

# ---------------------------------------------------------------------------
# Call DeepSeek
# ---------------------------------------------------------------------------
echo "==> asking DeepSeek ($MODEL) ..." >&2
RESPONSE=$(curl -sS "$DEEPSEEK_API_URL" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY" \
  -d "$PAYLOAD")

if [[ $RAW -eq 1 ]]; then
  printf '%s\n' "$RESPONSE"
  exit 0
fi

printf '%s' "$RESPONSE" > "$TMP/deepseek-response.json"
CONTENT=$(jq -r '.choices[0].message.content // empty' "$TMP/deepseek-response.json")
if [[ -z "$CONTENT" ]]; then
  echo "ERROR: DeepSeek returned no content" >&2
  printf '%s\n' "$RESPONSE" >&2
  exit 1
fi

printf '%s' "$CONTENT" > "$TMP/content.json"

LLM=$(   jq -r '.llm_generated // false' "$TMP/content.json")
CONF=$(  jq -r '.confidence    // 0'     "$TMP/content.json")
REASON=$(jq -r '.reason        // ""'    "$TMP/content.json")

# Human summary → stderr
{
  echo
  echo "===== Verdict ====="
  echo "llm_generated : $LLM"
  echo "confidence    : $CONF"
  echo "reason        : $REASON"
} >&2

# Machine-readable verdict → stdout
cat "$TMP/content.json"
echo

# GitHub Actions outputs (when running in CI)
if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
  {
    echo "llm_generated=$LLM"
    echo "confidence=$CONF"
    echo "reason<<__DETECT_LLM_REASON_EOF__"
    printf '%s\n' "$REASON"
    echo "__DETECT_LLM_REASON_EOF__"
  } >> "$GITHUB_OUTPUT"
fi
