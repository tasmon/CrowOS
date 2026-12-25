#!/usr/bin/env bash
# CrowOS image customisation, runs inside the archiso chroot at build time.
set -euo pipefail

echo "[CrowOS] Configuring the live image..."

# --- Machine ID and timezone -------------------------------------------------
# With an empty machine-id or no /etc/localtime, systemd-firstboot stops the
# live boot on a text prompt instead of starting the desktop.
rm -f /etc/machine-id
systemd-machine-id-setup
ln -sf /usr/share/zoneinfo/UTC /etc/localtime

# --- Locales ---------------------------------------------------------------
# Build the locale list from glibc's SUPPORTED file, with en_US.UTF-8 enabled.
# The installer can then enable any locale the user picks.
if [[ -f /usr/share/i18n/SUPPORTED ]]; then
    {
        echo "# CrowOS locale list (generated from glibc SUPPORTED)"
        while read -r locale charset; do
            if [[ "$locale" == "en_US.UTF-8" ]]; then
                printf '%s %s\n' "$locale" "$charset"
            else
                printf '#%s %s\n' "$locale" "$charset"
            fi
        done < /usr/share/i18n/SUPPORTED
    } > /etc/locale.gen
fi
locale-gen

# --- Live user: passwordless sudo, desktop groups ---------------------------
if ! id live >/dev/null 2>&1; then
    useradd -m -s /bin/bash -G wheel,video,audio,storage,input,power,network,rfkill live
fi
passwd -d live >/dev/null
install -d -m 0755 /etc/sudoers.d
printf 'live ALL=(ALL) NOPASSWD: ALL\n' > /etc/sudoers.d/10-live
chmod 0440 /etc/sudoers.d/10-live

# --- Services ---------------------------------------------------------------
systemctl enable NetworkManager.service >/dev/null 2>&1 || true
systemctl enable gdm.service >/dev/null 2>&1 || true
systemctl set-default graphical.target >/dev/null 2>&1 || true
ln -sf /usr/lib/systemd/system/gdm.service /etc/systemd/system/display-manager.service
mkdir -p /etc/systemd/system/graphical.target.wants
ln -sf /etc/systemd/system/crowos-installed-cleanup.service \
    /etc/systemd/system/graphical.target.wants/crowos-installed-cleanup.service

# --- GNOME Shell extension schemas -----------------------------------------
for schema_dir in /usr/share/gnome-shell/extensions/*/schemas; do
    if [[ -d "$schema_dir" ]]; then
        glib-compile-schemas "$schema_dir"
    fi
done

# --- Flatpak: add Flathub as a system remote --------------------------------
flatpak remote-add --system --if-not-exists flathub \
    https://dl.flathub.org/repo/flathub.flatpakrepo || \
    echo "[CrowOS] Flathub will be added from /etc/flatpak/remotes.d on first use"

# --- dconf system database --------------------------------------------------
dconf update

# --- Icon and desktop caches ------------------------------------------------
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t /usr/share/icons/hicolor >/dev/null 2>&1 || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications || true
fi

# --- Permissions ------------------------------------------------------------
chmod 0755 \
    /usr/local/bin/crowos-welcome \
    /usr/local/bin/crowos-installer \
    /usr/local/lib/crowos/installed-cleanup.sh

# --- Clean up live user cache ----------------------------------------------
rm -rf /home/live/.cache/* 2>/dev/null || true

echo "[CrowOS] Customisation complete."
