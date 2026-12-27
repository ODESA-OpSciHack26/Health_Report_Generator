#!/bin/sh
# Run the actual shell launcher from outside a directory containing spaces.
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export TRACE="$tmp/commands"
app="$tmp/Health Report"
mkdir "$app"
cp start.command start.sh "$app/"
touch "$app/report-arm64.tar.gz"
printf '%s\n' '#!/bin/sh' 'echo "$*" >> "$TRACE"' \
    'case "$1 $2" in "info --format") echo linux/aarch64;; "compose exec") echo test_only;; esac' > "$tmp/docker"
printf '%s\n' '#!/bin/sh' 'test "$1" = "http://127.0.0.1:8080/?token=test_only" && touch "$TRACE.open"' > "$tmp/open"
chmod +x "$tmp/open" "$tmp/docker"
ln -s "$tmp/open" "$tmp/xdg-open"
export PATH="$tmp:$PATH"
"$app/start.command"
test -f "$TRACE.open"
grep -q '^load -i report-arm64.tar.gz' "$TRACE"
grep -q 'up .*--wait ' "$TRACE"
mv "$app/report-arm64.tar.gz" "$app/report-amd64.tar.gz"
if "$app/start.command"; then exit 1; fi
