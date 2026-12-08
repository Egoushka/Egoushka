#!/usr/bin/env bash
# Clean-install check for the profile repo. A stranger's "install" here is reading it, so this acts as a stranger on a
# bare machine (fresh HOME, an empty working directory, a bare PATH, nothing from this checkout) and checks with curl
# alone that the published profile answers: the profile page and its README render, and every link in the README
# to a repository of the owner (and every image it loads from the owner's repositories) returns 200.
# github.com pages are used, not the API, so no rate limit applies and no token is needed. Exit 0 only when every
# step worked; a page that does not answer is a failure, never a skip.
set -euo pipefail

OWNER=Egoushka
REPO=Egoushka

fail() { echo "OUTSIDER-FAIL: $*" >&2; exit 1; }

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export HOME="$work/home"
mkdir -p "$HOME" "$work/empty"
cd "$work/empty"
export PATH=/usr/local/bin:/usr/bin:/bin
unset XDG_CONFIG_HOME XDG_DATA_HOME XDG_CACHE_HOME

command -v curl >/dev/null || fail "curl is required on the machine"

status() { curl -sS -L -o /dev/null -w '%{http_code}' -A 'outsider-check' "$1" || echo 000; }

echo "== the profile page and its README render"
code=$(status "https://github.com/$OWNER/$REPO")
[ "$code" = 200 ] || fail "https://github.com/$OWNER/$REPO answered HTTP $code"
curl -fsSL -A 'outsider-check' "https://raw.githubusercontent.com/$OWNER/$REPO/main/README.md" -o "$work/README.md" \
  || fail "the profile README cannot be fetched"
[ -s "$work/README.md" ] || fail "the profile README is empty"
grep -q '^#\|<h[1-6]' "$work/README.md" || fail "the profile README has no heading"

echo "== every link to a repository of $OWNER returns 200"
grep -oE "https://github\.com/$OWNER(/[A-Za-z0-9._/#?=&%~+-]*)?|https://raw\.githubusercontent\.com/$OWNER/[A-Za-z0-9._/%+-]*" "$work/README.md" \
  | sed 's/[.,;:]*$//' | sort -u > "$work/links"
n=$(wc -l < "$work/links")
[ "$n" -gt 0 ] || fail "the README links to no repository of $OWNER"
bad=0
while IFS= read -r url; do
  code=$(status "$url")
  if [ "$code" = 200 ]; then echo "ok   $url"; else echo "FAIL $url (HTTP $code)" >&2; bad=$((bad + 1)); fi
done < "$work/links"
[ "$bad" -eq 0 ] || fail "$bad of $n links do not answer 200"
echo "all $n links answer 200"
