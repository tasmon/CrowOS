# Contributing to CrowOS

Thanks for helping. CrowOS is an archiso-based Arch Linux distribution with a
GNOME 51 desktop, a Windows 11 style layout, original crow branding, Flatpak
and Calamares.

## Ground rules

- Use original artwork and CSS. Do not copy proprietary assets or themes
  from Microsoft or any other vendor.
- Keep third-party GNOME Shell extensions pinned by exact version, URL and
  SHA-256 checksum in `scripts/fetch-extensions.sh` and
  `branding/extension-pins.json`. Check that each extension still lists
  GNOME Shell 51 (or the current stable version) in its metadata.
- Keep the default app set small and useful.
- License new files under GPL-3.0.

## Before you open a pull request

1. If you changed an SVG under `branding/`, re-render the PNGs:
   `python3 scripts/render-assets.py` (needs `resvg-py` or `rsvg-convert`,
   plus Pillow).
2. Stage and fetch build assets:
   `bash scripts/stage-profile.sh && bash scripts/fetch-extensions.sh`
3. Run the static checks:
   `python3 scripts/verify.py` (needs PyYAML and tinycss2).
4. If you changed the ISO profile, build it on Arch with
   `sudo bash scripts/build-iso.sh`, then boot the ISO in QEMU (see README).
5. Update the README when you add or rename assets, packages, scripts or
   workflow steps.

## Where things live

- `branding/` - logo, wallpapers, Plymouth, GRUB, Syslinux artwork (SVG
  sources; PNGs are rendered by `scripts/render-assets.py`).
- `theme/CrowOS/` - GTK 3/4 and GNOME Shell theme.
- `iso/` - archiso profile: `profiledef.sh`, package list, `pacman.conf`,
  bootloader configs, and `airootfs/` with system settings and scripts.
- `scripts/` - rendering, staging, extension fetching, building, verification.
- `.github/workflows/` - CI build, release asset upload and PNG render.

## Commit and PR style

- Small, focused commits with a clear summary of *why*.
- Include the checks you ran in the pull request description.
- If a change cannot be tested without a VM boot, say so.

## Reporting problems

Open an issue with: what you expected, what happened, the ISO or commit,
QEMU/bare-metal details, and relevant logs (`journalctl -b`, Calamares log
in `/root/.cache/calamares/` or `/var/log/calamares.log`).
