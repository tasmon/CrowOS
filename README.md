# CrowOS

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/tasmon/Crow-OS?label=release&color=4f8cff)](https://github.com/tasmon/Crow-OS/releases/latest)
[![Build status](https://img.shields.io/github/actions/workflow/status/tasmon/Crow-OS/build.yml?label=build)](https://github.com/tasmon/Crow-OS/actions/workflows/build.yml)
[![Status: alpha](https://img.shields.io/badge/status-alpha-orange.svg)](#known-limits)
[![Base: Arch Linux](https://img.shields.io/badge/base-Arch%20Linux-1793d1?logo=archlinux&logoColor=white)](https://archlinux.org)
[![Desktop: GNOME 51](https://img.shields.io/badge/desktop-GNOME%2051-4a86cf?logo=gnome&logoColor=white)](https://www.gnome.org)
[![Platform: x86_64](https://img.shields.io/badge/platform-x86__64-5b6cff.svg)](#what-you-need)

CrowOS is an Arch Linux based desktop operating system with GNOME 51. It has
its own crow branding, a dark navy theme, a bottom centered dock, an app menu,
Flatpak with Flathub and a Calamares installer.

![CrowOS welcome window](docs/screenshots/welcome.png)

*The welcome window that opens on first login.*

![CrowOS installer finished](docs/screenshots/installer-finish.png)

*The installer at the finish step.*

![CrowOS live desktop in VirtualBox](docs/screenshots/virtualbox-desktop.png)

*The CrowOS live desktop in VirtualBox (1280 x 800).*

![CrowOS installed desktop](docs/screenshots/installed-desktop.png)

*The CrowOS desktop after a successful install.*

> **Early alpha.** The ISO has been boot tested in QEMU (UEFI) and in
> VirtualBox (BIOS and UEFI). The live session reaches the GNOME desktop.
> A full install was tested in VirtualBox (BIOS) with version 0.1.7: the
> installer finishes, the installed disk boots to the login screen, the login
> screen shows the small CrowOS logo, and the new user reaches the CrowOS
> desktop. UEFI install and real hardware are not tested yet. Treat
> it as a test build, not a daily system.

## What you need

- A 64-bit x86 PC or virtual machine (UEFI or BIOS).
- At least 4 GB RAM. 8 GB is better for the live desktop and installer.
- At least 25 GB of disk space for a full install. 32 GB or more is safer.
- A USB stick of 8 GB or more, to write the ISO and boot from it.
- A network connection if you want to install apps from Flathub.

## Download the ISO

1. Open the [Releases page](https://github.com/tasmon/Crow-OS/releases).
2. Open the latest release, **CrowOS 0.1.7 (alpha)**.
3. Download the `.iso` file and `SHA256SUMS` from the Assets list.
4. Check the download (Linux or macOS):

```bash
sha256sum -c SHA256SUMS
```

The ISO is about 2 GB. If the Assets list has no `.iso` file on the newest
release, the build failed or is still running. Check the Actions tab.

## Write the ISO to a USB stick

The ISO is a hybrid image. It boots from USB on both UEFI and BIOS systems.

**Linux and macOS with `dd`** (replace the device path):

```bash
lsblk                         # find the USB stick, for example /dev/sdX
sudo umount /dev/sdX* 2>/dev/null
sudo dd if=crowos-*.iso of=/dev/sdX bs=4M status=progress oflag=sync
sync
```

> Warning: `dd` writes to the whole device. A wrong `/dev/sdX` will erase that
> disk. Check the device path twice.

**Windows with Rufus**

1. Download Rufus from <https://rufus.ie>.
2. Choose the CrowOS ISO and your USB stick.
3. Use GPT for UEFI computers, or MBR if the PC is BIOS only.
4. Start. Let Rufus write in ISO mode when it asks.

**Any system with Ventoy**

1. Install Ventoy on the USB stick from <https://www.ventoy.net>.
2. Copy the CrowOS ISO onto the Ventoy stick. No extra step is needed.

## Try it in QEMU first

You can test the ISO in a virtual machine before you touch a USB stick.
Install QEMU first (`qemu-full` and `edk2-ovmf` on Arch).

```bash
qemu-img create -f qcow2 crowos-disk.qcow2 32G
qemu-system-x86_64 \
  -enable-kvm -cpu host -m 4096 -smp 2 \
  -bios /usr/share/edk2/x64/OVMF_CODE.4m.fd \
  -drive file=crowos-2026.12.25-x86_64.iso,media=cdrom,readonly=on \
  -drive file=crowos-disk.qcow2,if=virtio,format=qcow2 \
  -device virtio-vga-gl -display gtk,gl=on \
  -netdev user=id=n0 -device virtio-net-pci,netdev=n0
```

Change the ISO name to match the file you downloaded. On some systems the
OVMF firmware file is `/usr/share/OVMF/OVMF_CODE.fd` or
`/usr/share/ovmf/x64/OVMF_CODE.fd`. Without KVM, remove `-enable-kvm -cpu host`.

The live session logs in as the user `live` and opens GNOME. To test the BIOS
boot path, use `-cdrom crowos-2026.12.25-x86_64.iso -boot d -vga virtio` and drop
the `-bios` line.

## Install CrowOS

> Warning: the installer erases the disk you choose. Back up your files
> first. If you install in a virtual machine, use the empty virtual disk.

1. Boot the live image (USB stick or QEMU). Wait for the GNOME desktop.
2. Open **Install CrowOS** from the desktop or the app menu.
3. Pick language and keyboard, then choose the target disk and the partition
   layout. On UEFI systems the installer creates an EFI system partition.
4. Create your user account. The installer also sets a root password.
5. Review the summary, then start the install and wait for it to finish.
6. Reboot and remove the USB stick.

The live user `live` has passwordless sudo for the installer. On the first
boot of the installed system, a cleanup service removes the live user and
the live auto-login.

## First boot

- **Dark theme by default.** CrowOS starts in dark mode with a navy wallpaper,
  a bottom centered dock and an app menu button at the bottom left.
- **Welcome window.** A browser page, **Welcome to CrowOS**, opens on first
  login. Open it again from the app menu or the desktop entry.
- **Install apps.** Open **Software** and search for apps. Flathub is already
  set up as a remote. In a terminal:

```bash
flatpak remotes
flatpak install flathub <app-id>
```

- **Light mode and accent color.** Open **Settings → Appearance**. Choose
  **Light** or **Dark** and pick an accent color. The light wallpaper is
  installed at `/usr/share/backgrounds/crowos/crowos-light.png`; set it in
  **Settings → Background** if you want it.
- **Window buttons** are minimize, maximize and close, on the right.

## Known limits

- **Installer.** The Calamares installer was tested in VirtualBox (BIOS,
  Erase disk) only. UEFI install, custom partitioning and install on real
  hardware are not tested.
- **Tested virtual machines.** QEMU (UEFI) and VirtualBox (BIOS and UEFI)
  reach the live GNOME desktop. Other virtual machines and real hardware are
  not tested.
- **Alpha software.** Expect bugs. Do not use it for important data yet.
- **Style scope.** Files, Settings and Software use libadwaita and follow
  dark/light mode and accent color, but not the CrowOS GTK stylesheet.

## Build the ISO yourself

Arch Linux is the simplest build host. Run as root on Arch (or an
`archlinux` container with `--privileged`).

```bash
pacman -Syu --noconfirm archiso git curl unzip python python-pyyaml \
    python-tinycss2 python-pillow librsvg
git clone https://github.com/tasmon/Crow-OS.git
cd Crow-OS
sudo bash scripts/build-iso.sh
```

The ISO is written to `out/`. The build script renders PNGs from SVG sources,
stages the theme and branding into `iso/`, downloads the pinned extensions
with SHA-256 checks, runs the static checks, builds the Calamares installer
package from its AUR source into `/repo`, and then runs `mkarchiso`.
Calamares is not in the official Arch repositories, so the build compiles it
(about 5 to 15 minutes) before building the ISO.

Manual steps, if you prefer:

```bash
python3 scripts/render-assets.py
bash scripts/stage-profile.sh
bash scripts/fetch-extensions.sh
python3 scripts/verify.py
sudo bash scripts/build-calamares.sh
sudo mkarchiso -v -w work -o out iso
```

To build in CI, push to `main` or run **Build CrowOS ISO** in the Actions tab.
Pushing a tag like `v0.1.7` or publishing a release also runs the release job
that attaches the ISO and `SHA256SUMS` to the GitHub release.

## Project layout

```
.github/workflows/     build.yml (ISO + release), render-assets.yml (PNG bot commit)
branding/              logo, wallpapers, Plymouth, GRUB, Syslinux (SVG sources)
theme/CrowOS/          GTK 3/4 + GNOME Shell theme
iso/                   archiso profile (profiledef.sh, packages, airootfs, boot)
scripts/               render-assets, stage-profile, fetch-extensions, build-iso, verify
README.md, CONTRIBUTING.md, LICENSE (GPL-3.0)
```

## What is configured

- **Base:** Arch Linux with archiso (profile format 92), Linux kernel, GNOME 51,
  GDM, NetworkManager, PipeWire, Mesa, Firefox, Files, Terminal, Text Editor,
  Screenshot, Archive Manager, Settings, Software, Flatpak and Calamares.
- **Extensions, pinned with SHA-256:** ArcMenu 70.0 (`11` layout), Dash to Dock
  v111 (bottom, fixed), Rounded Window Corners Reborn 26, and User Themes from
  `gnome-shell-extensions`. Pins live in `branding/extension-pins.json` and
  `scripts/fetch-extensions.sh`.
- **Theme:** original CSS in `theme/CrowOS/`; imports stock Adwaita, GTK
  Default and GNOME Shell CSS as a base, then applies CrowOS colors and shapes.
- **Defaults:** system dconf at `/etc/dconf/db/local.d/00-crowos` sets the
  theme, wallpapers, `button-layout=':minimize,maximize,close'`, accent color
  `blue`, dock and Start menu options, and favorite apps.
- **Boot and login:** GRUB (UEFI) and Syslinux (BIOS) menus, kernel parameters
  `quiet splash`, Plymouth theme, GDM auto-login for `live`, and a small
  CrowOS logo on the login screen.
- **Installer:** Calamares with CrowOS branding and a Qt style sheet.
- **PNG artwork:** generated by `scripts/render-assets.py` from the SVG
  sources. The `Render PNG artwork` workflow commits rendered PNGs back to the
  repository after changes.

## Checks and limits of this repository

Run the static checks with `python3 scripts/verify.py`. They cover shell
syntax, YAML, JSON, SVG XML, CSS, INI/dconf files, the archiso profile,
bootloader and Plymouth files, Calamares config and branding files, and
staged assets after `render-assets.py`, `stage-profile.sh` and
`fetch-extensions.sh`.

The checks cannot prove that the ISO builds or boots. The GitHub Actions
build runs `mkarchiso`, and live boot and install tests in QEMU and
VirtualBox were run with temporary scripts, not on every change. See
**Known limits** above.

## Developer and license

CrowOS is developed by **LinkCore XYZ**.

- Website: <https://www.linkcore.xyz>
- Email: <info@linkcore.xyz>

See [CONTRIBUTING.md](CONTRIBUTING.md). CrowOS is licensed under GPL-3.0; see
[LICENSE](LICENSE). Third-party extensions keep their own licenses.
