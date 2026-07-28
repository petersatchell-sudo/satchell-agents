#!/usr/bin/env bash
# Repo Sentinel — Stage 1: read-and-flag secret scan.
# Never mutates the target repo. Run manually for now; Stage 2 (scheduling)
# is a separate, later step — see README.md.
#
# Usage: ./scan.sh /path/to/local/repo/clone

set -euo pipefail

TARGET="${1:?Usage: ./scan.sh /path/to/repo}"
REPORT_DIR="./reports"
DATE_TAG="$(date +%Y-%m-%d)"
REPO_NAME="$(basename "$TARGET")"
mkdir -p "$REPORT_DIR"

echo "== Repo Sentinel Stage 1 scan: $REPO_NAME =="

# --- gitleaks: full history + working tree ---
if ! command -v gitleaks &> /dev/null; then
  echo "gitleaks not found — install from https://github.com/gitleaks/gitleaks/releases"
  exit 1
fi

echo "-- gitleaks: full git history --"
gitleaks detect --source "$TARGET" -v \
  --report-format json \
  --report-path "$REPORT_DIR/${DATE_TAG}-${REPO_NAME}-gitleaks.json" \
  || GITLEAKS_EXIT=$?

# --- trufflehog3: cross-check with a second detector ---
if ! command -v trufflehog3 &> /dev/null; then
  echo "trufflehog3 not found — install with: pip install trufflehog3 --break-system-packages"
  exit 1
fi

echo "-- trufflehog3: cross-check --"
trufflehog3 -f json -o "$REPORT_DIR/${DATE_TAG}-${REPO_NAME}-trufflehog.json" "$TARGET" \
  || TRUFFLEHOG_EXIT=$?

# --- commit-email exposure check (same hygiene bucket, not a secret per se) ---
echo "-- commit author emails in history --"
EMAILS=$(git -C "$TARGET" log --format='%ae' | sort -u)
echo "$EMAILS"
if echo "$EMAILS" | grep -vq "users.noreply.github.com"; then
  echo "⚑ FLAG: at least one commit uses a non-noreply email — see README.md 'Fixing an exposed email' section."
fi

echo ""
echo "Done. Reports in $REPORT_DIR/. This script only reads and reports —"
echo "it never rewrites history or force-pushes. Remediation is a separate,"
echo "manual, human-approved step (Rule 3: irreversible actions get a checkpoint)."
