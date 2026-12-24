#!/usr/bin/env bash
# Build the CrowOS ISO. Run as root on an Arch Linux machine with archiso.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ "${EUID}" -ne 0 ]]; then
    echo "error: run this script as root (sudo), mkarchiso needs root" >&2
    exit 1
fi

for cmd in mkarchiso pacman curl unzip sha256sum python3; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "error: required command not found: $cmd" >&2
        exit 1
    fi
done

echo "[CrowOS] Rendering PNG artwork from SVG sources..."
python3 "$ROOT/scripts/render-assets.py"

echo "[CrowOS] Staging profile assets..."
"$ROOT/scripts/stage-profile.sh"

echo "[CrowOS] Fetching pinned GNOME Shell extensions..."
"$ROOT/scripts/fetch-extensions.sh"

echo "[CrowOS] Verifying project files..."
python3 "$ROOT/scripts/verify.py"

echo "[CrowOS] Building the Calamares installer package..."
"$ROOT/scripts/build-calamares.sh"

mkdir -p "$ROOT/out" "$ROOT/work"
echo "[CrowOS] Building ISO (this takes a while)..."
mkarchiso -v -w "$ROOT/work" -o "$ROOT/out" "$ROOT/iso"

echo "[CrowOS] Build finished. ISO files:"
ls -lh "$ROOT/out/"*.iso
