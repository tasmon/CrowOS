#!/usr/bin/env bash
# CrowOS: remove live-medium settings on the first boot of an installed system.
# This unit is skipped on the live ISO because /run/archiso exists there.
set -u

# Remove GDM automatic login for the live user
if [[ -f /etc/gdm/custom.conf ]] && grep -q '^AutomaticLogin=live$' /etc/gdm/custom.conf; then
    sed -i -e '/^AutomaticLoginEnable=/d' -e '/^AutomaticLogin=live$/d' /etc/gdm/custom.conf
fi

# Remove the passwordless live sudo rule
rm -f /etc/sudoers.d/10-live

# Remove the live user from the installed system
if id live >/dev/null 2>&1; then
    userdel -r live >/dev/null 2>&1 || true
fi

# This service only needs to run once
systemctl disable crowos-installed-cleanup.service >/dev/null 2>&1 || true
systemctl daemon-reload >/dev/null 2>&1 || true

exit 0
