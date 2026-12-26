#!/usr/bin/env bash
# Stage themes, branding artwork and boot assets into the archiso profile.
# The staged copies are build products and are ignored by git.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROFILE="$ROOT/iso"
AI="$PROFILE/airootfs"
BRAND="$ROOT/branding"
THEME="$ROOT/theme"

need_file() {
    if [[ ! -f "$1" ]]; then
        echo "error: missing file: $1" >&2
        echo "hint: run 'python3 scripts/render-assets.py' to render PNGs from SVG" >&2
        exit 1
    fi
}

for f in \
    "$BRAND/logo/crowos-logo.svg" \
    "$BRAND/logo/crowos-logo-256.png" \
    "$BRAND/logo/crowos-mark.png" \
    "$BRAND/logo/crowos-symbolic.svg" \
    "$BRAND/wallpaper/crowos-wallpaper-dark.png" \
    "$BRAND/wallpaper/crowos-wallpaper-light.png" \
    "$BRAND/grub/background.png" \
    "$BRAND/syslinux/splash.png" \
    "$BRAND/plymouth/ring.png" \
    "$BRAND/plymouth/bar_bg.png" \
    "$BRAND/plymouth/bar_fill.png"; do
    need_file "$f"
done

install -d \
    "$AI/usr/share/themes" \
    "$AI/usr/share/plymouth/themes/crowos" \
    "$AI/usr/share/backgrounds/crowos" \
    "$AI/usr/share/crowos/welcome" \
    "$AI/usr/share/pixmaps" \
    "$AI/usr/share/icons/hicolor/scalable/apps" \
    "$AI/usr/share/icons/hicolor/scalable/actions" \
    "$AI/usr/share/icons/hicolor/256x256/apps" \
    "$AI/etc/calamares/branding/crowos" \
    "$PROFILE/grub/themes/crowos" \
    "$PROFILE/grub/fonts" \
    "$PROFILE/syslinux"

# --- Desktop theme ----------------------------------------------------------
rm -rf "$AI/usr/share/themes/CrowOS"
cp -a "$THEME/CrowOS" "$AI/usr/share/themes/CrowOS"

# --- Plymouth boot splash ---------------------------------------------------
cp -a "$BRAND/plymouth/." "$AI/usr/share/plymouth/themes/crowos/"
cp "$BRAND/wallpaper/crowos-wallpaper-dark.png" \
    "$AI/usr/share/plymouth/themes/crowos/background.png"
cp "$BRAND/logo/crowos-mark.png" \
    "$AI/usr/share/plymouth/themes/crowos/logo.png"

# --- Wallpapers -------------------------------------------------------------
cp "$BRAND/wallpaper/crowos-wallpaper-dark.png" \
    "$AI/usr/share/backgrounds/crowos/crowos-dark.png"
cp "$BRAND/wallpaper/crowos-wallpaper-light.png" \
    "$AI/usr/share/backgrounds/crowos/crowos-light.png"

# --- Logos and icons --------------------------------------------------------
cp "$BRAND/logo/crowos-logo.svg" \
    "$AI/usr/share/icons/hicolor/scalable/apps/crowos-logo.svg"
cp "$BRAND/logo/crowos-symbolic.svg" \
    "$AI/usr/share/icons/hicolor/scalable/actions/crowos-symbolic.svg"
cp "$BRAND/logo/crowos-logo-256.png" \
    "$AI/usr/share/icons/hicolor/256x256/apps/crowos-logo.png"
cp "$BRAND/logo/crowos-logo-256.png" \
    "$AI/usr/share/pixmaps/crowos-logo.png"
# GNOME 51 draws the greeter logo at its natural size, so use the 64 px icon.
cp "$BRAND/logo/crowos-logo-64.png" \
    "$AI/usr/share/pixmaps/crowos-logo-64.png"
cp "$BRAND/logo/crowos-logo.svg" \
    "$AI/usr/share/crowos/crowos-logo.svg"

# --- GDM login screen background is read from the wallpaper path ------------

# --- Calamares installer branding ------------------------------------------
cp "$BRAND/logo/crowos-logo-256.png" \
    "$AI/etc/calamares/branding/crowos/logo.png"
cp "$BRAND/logo/crowos-logo-256.png" \
    "$AI/etc/calamares/branding/crowos/welcome.png"
cp "$BRAND/wallpaper/crowos-wallpaper-dark.png" \
    "$AI/etc/calamares/branding/crowos/wallpaper.png"

# --- GRUB theme -------------------------------------------------------------
cp "$BRAND/grub/theme.txt" "$PROFILE/grub/themes/crowos/theme.txt"
cp "$BRAND/grub/background.png" "$PROFILE/grub/themes/crowos/background.png"
cp "$BRAND/grub/pixmaps/"*.png "$PROFILE/grub/themes/crowos/"

# --- GRUB font (needed by grub.cfg loadfont for the graphical theme) --------
grub_font="/usr/share/grub/unicode.pf2"
if [[ ! -f "$grub_font" ]]; then
    echo "error: missing $grub_font (install the grub package)" >&2
    exit 1
fi
cp "$grub_font" "$PROFILE/grub/fonts/unicode.pf2"

# --- Syslinux splash --------------------------------------------------------
cp "$BRAND/syslinux/splash.png" "$PROFILE/syslinux/splash.png"

echo "[CrowOS] Profile assets staged."
