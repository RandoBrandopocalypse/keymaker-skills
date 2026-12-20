#!/usr/bin/env bash
# Generic leak scanner for this kit.
# Usage: scrub-check.sh [target-dir]
# Optional: SCRUB_BLOCKLIST=/path/to/blocklist.txt
#   Blocklist format (kept outside this repo):
#     # comment
#     term            -> case-insensitive match; word-bounded when the term is a name
#     cs:Term         -> case-sensitive word-bounded match (for short tokens)
#     path-or-id      -> substring match when the term contains / or @ or is an ID
# Exit 0 only when the leak count is 0.

set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT_DIR=$(cd "$SCRIPT_DIR/.." && pwd)
TARGET=${1:-"$ROOT_DIR"}

if [[ ! -d "$TARGET" ]]; then
  printf 'error: target is not a directory: %s\n' "$TARGET" >&2
  exit 2
fi

TARGET=$(cd "$TARGET" && pwd)

# Sensitive path fragments are built at runtime so this file does not contain
# the assembled literals.
ORG_PATH="/workspace/"$(printf '%s' 'org')
VAULT_PATH_A="/""$(printf '%s' 'vault')""/"
VAULT_PATH_B="/""$(printf '%s' 'Vault')""/"
HOME_BOX="/home/"$(printf '%s' 'box')"/"
STORE_PATH="/cursor/"$(printf '%s' 'stores')"/"

DOLLAR_RE='\$[0-9]'
USD_RE='\bUSD[[:space:]]*[0-9]'
PHONE_RE='(\+1[-.\s]?)?(\(?[0-9]{3}\)?[-.\s])[0-9]{3}[-.\s][0-9]{4}'
UUID_RE='[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
EMAIL_RE='[A-Za-z0-9._%+\-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
ST_ID_RE='[A-Z2-7]{7}(-[A-Z2-7]{7}){7}'

TMPDIR_SCAN=$(mktemp -d)
trap 'rm -rf "$TMPDIR_SCAN"' EXIT
HITS="$TMPDIR_SCAN/hits.txt"
: > "$HITS"

# List text-ish files; skip git and common binaries.
# Use a read loop instead of mapfile so macOS Bash 3.2 can run this scan.
FILES=()
while IFS= read -r -d '' file; do
  FILES+=("$file")
done < <(
  find "$TARGET" \
    -type f \
    ! -path '*/.git/*' \
    ! -path '*/.git' \
    ! -name '*.png' ! -name '*.jpg' ! -name '*.jpeg' ! -name '*.gif' \
    ! -name '*.webp' ! -name '*.ico' ! -name '*.pdf' ! -name '*.mp4' \
    ! -name '*.zip' ! -name '*.gz' ! -name '*.woff' ! -name '*.woff2' \
    -print0
)

scan_regex() {
  local label=${1}
  local pattern=${2}
  local f
  for f in "${FILES[@]+"${FILES[@]}"}"; do
    [[ -n "$f" ]] || continue
    # -I skips binary; keep going if a file cannot be read
    grep -n -E -I -e "$pattern" "$f" 2>/dev/null | while IFS= read -r line; do
      printf '%s\t%s\t%s\n' "$label" "$f" "$line" >> "$HITS"
    done || true
  done
}

scan_fixed() {
  local label=${1}
  local needle=${2}
  local grep_opts=${3}
  local f
  for f in "${FILES[@]+"${FILES[@]}"}"; do
    [[ -n "$f" ]] || continue
    grep -n -I $grep_opts -F -e "$needle" "$f" 2>/dev/null | while IFS= read -r line; do
      printf '%s\t%s\t%s\n' "$label" "$f" "$line" >> "$HITS"
    done || true
  done
}

scan_word() {
  local label=${1}
  local term=${2}
  local flags=${3}   # empty or -i
  local escaped
  escaped=$(printf '%s' "$term" | sed -e 's/[.[\*^$(){}?+|/]/\\&/g')
  local f
  for f in "${FILES[@]+"${FILES[@]}"}"; do
    [[ -n "$f" ]] || continue
    grep -n -E -I $flags -e "\\b${escaped}\\b" "$f" 2>/dev/null | while IFS= read -r line; do
      printf '%s\t%s\t%s\n' "$label" "$f" "$line" >> "$HITS"
    done || true
  done
}

echo "scrub-check"
echo "target: $TARGET"
echo

echo "== generic patterns =="
scan_fixed "internal-org-path" "$ORG_PATH" "-i"
scan_fixed "vault-path" "$VAULT_PATH_A" "-i"
scan_fixed "vault-path" "$VAULT_PATH_B" ""
scan_fixed "internal-home-box-path" "$HOME_BOX" ""
scan_fixed "internal-store-path" "$STORE_PATH" ""
scan_regex "dollar-amount" "$DOLLAR_RE"
scan_regex "dollar-amount" "$USD_RE"
scan_regex "phone-number" "$PHONE_RE"
scan_regex "uuid" "$UUID_RE"
scan_regex "email" "$EMAIL_RE"
scan_regex "syncthing-device-id" "$ST_ID_RE"

if [[ -n "${SCRUB_BLOCKLIST:-}" ]]; then
  if [[ ! -f "$SCRUB_BLOCKLIST" ]]; then
    printf 'error: SCRUB_BLOCKLIST is set but not a file: %s\n' "$SCRUB_BLOCKLIST" >&2
    exit 2
  fi
  echo
  echo "== external blocklist =="
  echo "file: $SCRUB_BLOCKLIST"
  while IFS= read -r raw || [[ -n "$raw" ]]; do
    # strip comments and whitespace
    term=${raw%%#*}
    term=$(printf '%s' "$term" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')
    [[ -n "$term" ]] || continue
    mode=word-i
    if [[ "$term" == cs:* ]]; then
      term=${term#cs:}
      mode=word-cs
    elif [[ "$term" == *'/'* || "$term" == *'@'* || "$term" == *'*'* || ${#term} -ge 20 ]]; then
      mode=fixed-i
    fi
    case "$mode" in
      word-i)  scan_word "blocklist:$term" "$term" "-i" ;;
      word-cs) scan_word "blocklist:$term" "$term" "" ;;
      fixed-i) scan_fixed "blocklist:$term" "$term" "-i" ;;
    esac
  done < "$SCRUB_BLOCKLIST"
fi

echo
if [[ ! -s "$HITS" ]]; then
  echo "LEAKS: 0"
  exit 0
fi

# Stable unique report
sort -u "$HITS" | while IFS=$'\t' read -r label file rest; do
  rel=${file#"$TARGET"/}
  printf '  [%s] %s:%s\n' "$label" "$rel" "$rest"
done

COUNT=$(sort -u "$HITS" | wc -l | tr -d ' ')
echo
echo "LEAKS: $COUNT"
exit 1
