#!/usr/bin/env bash
# Download the pinned GNOME Shell extensions into the archiso profile.
# Every extension is pinned by exact version, URL and SHA-256 checksum.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${1:-$ROOT/iso/airootfs/usr/share/gnome-shell/extensions}"

mkdir -p "$DEST"

# fetch <uuid> <version-label> <url> <sha256>
fetch() {
    local uuid="$1" label="$2" url="$3" sha="$4"
    local tmp
    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' RETURN

    echo "[CrowOS] Fetching $uuid $label"
    curl -fsSL --retry 3 --retry-delay 2 -o "$tmp/ext.zip" "$url"

    if ! printf '%s  %s\n' "$sha" "$tmp/ext.zip" | sha256sum -c -; then
        echo "error: checksum mismatch for $uuid" >&2
        exit 1
    fi

    rm -rf "${DEST:?}/$uuid"
    mkdir -p "$DEST/$uuid"
    unzip -q "$tmp/ext.zip" -d "$DEST/$uuid"

    if [[ ! -f "$DEST/$uuid/metadata.json" ]]; then
        echo "error: $uuid has no metadata.json" >&2
        exit 1
    fi
    python3 - "$DEST/$uuid/metadata.json" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    meta = json.load(fh)
print(
    "  -> %s version %s (version-name %s), shell versions %s"
    % (
        meta.get("uuid"),
        meta.get("version"),
        meta.get("version-name", "-"),
        ",".join(meta.get("shell-version", [])),
    )
)
PY
}

# Pinned GNOME Shell extensions for GNOME 51
# ArcMenu 70.0 (extensions.gnome.org pk 75483)
fetch "arcmenu@arcmenu.com" "70.0" \
    "https://extensions.gnome.org/review/download/75483.shell-extension.zip" \
    "ef414c90dcb5f2b0c6ccb5f8e59fd9963c584789d3d8d26740ddb731100c4b40"

# Dash to Dock v111 (Ubuntu release, extensions.gnome.org v111)
fetch "dash-to-dock@micxgx.gmail.com" "v111" \
    "https://github.com/ubuntu/dash-to-dock/releases/download/extensions.gnome.org-v111/dash-to-dock@micxgx.gmail.com.zip" \
    "b6812069989e6d29c059707ad8d82a163eb44f7127899ec7f0920ee75207fb99"

# Rounded Window Corners Reborn 26 (extensions.gnome.org pk 78149)
fetch "rounded-window-corners@fxgn" "26" \
    "https://extensions.gnome.org/review/download/78149.shell-extension.zip" \
    "5c9e7b1b3def34c7fabb2054bb128a65394017eadd902f1606b0aedd506d8c2f"

echo "[CrowOS] Extensions installed into $DEST"
