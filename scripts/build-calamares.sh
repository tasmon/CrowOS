#!/usr/bin/env bash
# Build the Calamares installer package from the AUR and add it to the local
# pacman repository used by the CrowOS profile (see iso/pacman.conf).
# Calamares is not in the official Arch repositories, so it is built here.
set -euo pipefail

PKGS=(
    base-devel
    pacman-contrib
    cmake
    ninja
    extra-cmake-modules
    libglvnd
    qt6-tools
    qt6-translations
    kcoreaddons
    kpmcore
    libpwquality
    qt6-declarative
    qt6-svg
    yaml-cpp
)

REPO_DIR="/repo"

fetch_source() {
    local dest="$1"
    rm -rf "$dest"
    mkdir -p "$dest"
    curl -fsSL https://aur.archlinux.org/cgit/aur.git/snapshot/calamares.tar.gz \
        | tar -xz -C "$dest" --strip-components=1
}

if [[ "${EUID}" -eq 0 ]]; then
    echo "[CrowOS] Installing Calamares build dependencies..."
    pacman -S --noconfirm --needed "${PKGS[@]}"

    if ! id builder >/dev/null 2>&1; then
        useradd -m builder
    fi
    work="/tmp/crowos-calamares"
    fetch_source "$work"
    chown -R builder "$work"
    echo "[CrowOS] Building Calamares as the 'builder' user (makepkg refuses root)..."
    su builder -c "cd '$work' && makepkg --noconfirm --nodeps"

    mkdir -p "$REPO_DIR"
    cp "$work"/calamares-*.pkg.tar.zst "$REPO_DIR/"
    repo-add "$REPO_DIR/crowos-local.db.tar.gz" "$REPO_DIR"/calamares-*.pkg.tar.zst
    chmod -R a+rX "$REPO_DIR"
else
    echo "[CrowOS] Installing Calamares build dependencies with sudo..."
    sudo pacman -S --noconfirm --needed "${PKGS[@]}"

    work="$(mktemp -d)"
    trap 'rm -rf "$work"' EXIT
    fetch_source "$work"
    echo "[CrowOS] Building Calamares (makepkg refuses root)..."
    (cd "$work" && makepkg --noconfirm --nodeps)

    sudo mkdir -p "$REPO_DIR"
    sudo cp "$work"/calamares-*.pkg.tar.zst "$REPO_DIR/"
    sudo repo-add "$REPO_DIR/crowos-local.db.tar.gz" "$REPO_DIR"/calamares-*.pkg.tar.zst
    sudo chmod -R a+rX "$REPO_DIR"
fi

echo "[CrowOS] Calamares package is in $REPO_DIR (local pacman repository)."
