#!/usr/bin/env python3
"""Static checks for the CrowOS repository.

Checks shell syntax, YAML, JSON, SVG/XML, CSS, ini-style files, the archiso
profile, files referenced by configs, and staged build assets. It does not
build or boot the ISO.

Run from the repository root after:
  python3 scripts/render-assets.py
  bash scripts/stage-profile.sh
  bash scripts/fetch-extensions.sh
"""

from __future__ import annotations

import configparser
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE = ROOT / "iso"
AI = PROFILE / "airootfs"

errors: list[str] = []
checked: list[str] = []


def ok(msg: str) -> None:
    checked.append(msg)


def fail(msg: str) -> None:
    errors.append(msg)


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)


def yaml_load(path: Path):
    import yaml

    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


SHELL_SCRIPTS = [
    "iso/profiledef.sh",
    "iso/airootfs/root/customize_airootfs.sh",
    "iso/airootfs/usr/local/bin/crowos-welcome",
    "iso/airootfs/usr/local/bin/crowos-installer",
    "iso/airootfs/usr/local/lib/crowos/installed-cleanup.sh",
    "scripts/stage-profile.sh",
    "scripts/fetch-extensions.sh",
    "scripts/build-iso.sh",
]


def check_shell() -> None:
    for rel in SHELL_SCRIPTS:
        path = ROOT / rel
        if not path.exists():
            fail(f"missing shell script: {rel}")
            continue
        res = run(["bash", "-n", str(path)])
        if res.returncode != 0:
            fail(f"bash syntax error in {rel}: {res.stderr.strip()}")
        else:
            ok(f"shell syntax: {rel}")


def check_profile() -> None:
    for rel in ["profiledef.sh", "packages.x86_64", "pacman.conf"]:
        if not (PROFILE / rel).is_file():
            fail(f"archiso profile is missing {rel}")
        else:
            ok(f"archiso profile file: iso/{rel}")

    text = (PROFILE / "profiledef.sh").read_text(encoding="utf-8")
    for var in ["iso_name", "iso_label", "iso_publisher", "iso_application",
                "iso_version", "install_dir", "bootmodes", "pacman_conf",
                "airootfs_image_type", "airootfs_image_tool_options",
                "file_permissions"]:
        if not re.search(rf"^{var}=", text, re.M):
            fail(f"profiledef.sh does not define {var}")
    for mode in ["bios.syslinux", "uefi.grub"]:
        if mode not in text:
            fail(f"profiledef.sh bootmodes is missing {mode}")
    ok("profiledef.sh variables and bootmodes")

    pkgs = [
        line.strip()
        for line in (PROFILE / "packages.x86_64").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    for pkg in ["gnome-shell", "gdm", "flatpak", "gnome-software", "firefox",
                "nautilus", "gnome-terminal", "gnome-text-editor",
                "gnome-screenshot", "file-roller", "gnome-control-center",
                "plymouth", "calamares", "grub", "syslinux",
                "mkinitcpio-archiso", "gnome-shell-extensions"]:
        if pkg not in pkgs:
            fail(f"packages.x86_64 is missing required package: {pkg}")
    ok(f"packages.x86_64 contains {len(pkgs)} packages and the required app set")

    for rel in ["grub/grub.cfg", "grub/loopback.cfg",
                "grub/themes/crowos/theme.txt", "syslinux/syslinux.cfg",
                "syslinux/archiso_sys.cfg", "syslinux/archiso_sys-linux.cfg",
                "syslinux/archiso_head.cfg", "syslinux/archiso_tail.cfg",
                "syslinux/splash.png"]:
        if not (PROFILE / rel).is_file():
            fail(f"missing boot file: iso/{rel}")
    ok("bootloader config files present")


def check_grub_theme() -> None:
    theme_dir = PROFILE / "grub/themes/crowos"
    if not theme_dir.is_dir():
        fail("GRUB theme directory is missing (run stage-profile.sh)")
        return
    theme_txt = (theme_dir / "theme.txt").read_text(encoding="utf-8")
    for match in re.finditer(r'"([A-Za-z0-9_./-]+\.png)"', theme_txt):
        name = match.group(1)
        if "*" in name:
            if not list(theme_dir.glob(name.replace("*", ""))):
                fail(f"grub theme pixmaps missing for pattern {name}")
        elif not (theme_dir / name).is_file():
            fail(f"grub theme file missing: {name}")
    if "background.png" in theme_txt and not (theme_dir / "background.png").is_file():
        fail("grub theme background.png missing")
    ok("GRUB theme references resolve")


def check_yaml() -> None:
    try:
        import yaml  # noqa: F401
    except ImportError:
        fail("PyYAML is not installed; cannot parse YAML files")
        return

    files = [
        ".github/workflows/build.yml",
        ".github/workflows/render-assets.yml",
        "iso/airootfs/etc/calamares/settings.conf",
    ]
    files += sorted(
        str(p.relative_to(ROOT))
        for p in (AI / "etc/calamares/modules").glob("*.conf")
    )
    for rel in files:
        try:
            data = yaml_load(ROOT / rel)
            if data is None:
                fail(f"YAML file is empty: {rel}")
            else:
                ok(f"YAML parses: {rel}")
        except Exception as exc:  # noqa: BLE001
            fail(f"YAML error in {rel}: {exc}")

    try:
        desc = yaml_load(
            AI / "etc/calamares/branding/crowos/branding.desc"
        )
        if not desc or desc.get("componentName") != "crowos":
            fail("Calamares branding.desc has no componentName crowos")
        else:
            ok("YAML parses: Calamares branding.desc")
    except Exception as exc:  # noqa: BLE001
        fail(f"YAML error in branding.desc: {exc}")

    wf_path = ROOT / ".github/workflows/build.yml"
    if wf_path.exists():
        wf = yaml_load(wf_path)
        if not wf or "jobs" not in wf:
            fail("workflow has no jobs")
        else:
            triggers = wf.get("on", wf.get(True))
            if not triggers:
                fail("workflow has no 'on' triggers")
            if "build" not in wf["jobs"] or "release" not in wf["jobs"]:
                fail("workflow must define build and release jobs")
            else:
                ok("workflow defines triggers, build job and release job")


def check_json() -> None:
    try:
        json.loads((ROOT / "branding/extension-pins.json").read_text(encoding="utf-8"))
        ok("JSON parses: branding/extension-pins.json")
    except Exception as exc:  # noqa: BLE001
        fail(f"JSON error in extension-pins.json: {exc}")


def check_svg() -> None:
    svgs = sorted(ROOT.glob("branding/**/*.svg"))
    if not svgs:
        fail("no SVG files found")
    for path in svgs:
        try:
            ET.parse(path)
            ok(f"SVG XML parses: {path.relative_to(ROOT)}")
        except Exception as exc:  # noqa: BLE001
            fail(f"SVG XML error in {path.relative_to(ROOT)}: {exc}")


def check_css() -> None:
    try:
        import tinycss2
    except ImportError:
        fail("tinycss2 is not installed; cannot parse CSS files")
        return

    css_files = sorted((ROOT / "theme/CrowOS").glob("**/*.css"))
    for path in css_files:
        text = path.read_text(encoding="utf-8")
        nodes = tinycss2.parse_stylesheet(text, skip_comments=True, skip_whitespace=True)
        bad = [n for n in nodes if n.type == "error"]
        if bad:
            fail(f"CSS error in {path.relative_to(ROOT)}: {bad[0].message}")
        elif text.count("{") != text.count("}"):
            fail(f"unbalanced braces in {path.relative_to(ROOT)}")
        else:
            ok(f"CSS parses: {path.relative_to(ROOT)}")


def check_ini() -> None:
    files = [
        "theme/CrowOS/index.theme",
        "branding/plymouth/crowos.plymouth",
        "iso/airootfs/etc/plymouth/plymouthd.conf",
        "iso/airootfs/etc/gdm/custom.conf",
        "iso/airootfs/usr/share/applications/crowos-welcome.desktop",
        "iso/airootfs/usr/share/applications/crowos-installer.desktop",
        "iso/airootfs/etc/xdg/autostart/crowos-welcome.desktop",
        "iso/airootfs/etc/systemd/system/crowos-installed-cleanup.service",
    ]
    for rel in files:
        path = ROOT / rel
        if not path.is_file():
            fail(f"missing ini file: {rel}")
            continue
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        try:
            parser.read(path, encoding="utf-8")
            ok(f"INI parses: {rel}")
        except Exception as exc:  # noqa: BLE001
            fail(f"INI error in {rel}: {exc}")


def check_dconf() -> None:
    path = AI / "etc/dconf/db/local.d/00-crowos"
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        parser.read(path, encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        fail(f"dconf keyfile parse error: {exc}")
        return
    for section in [
        "org/gnome/desktop/interface",
        "org/gnome/desktop/wm/preferences",
        "org/gnome/desktop/background",
        "org/gnome/login-screen",
        "org/gnome/shell",
        "org/gnome/shell/extensions/user-theme",
        "org/gnome/shell/extensions/arcmenu",
        "org/gnome/shell/extensions/dash-to-dock",
    ]:
        if section not in parser:
            fail(f"dconf keyfile missing section [{section}]")
    if parser.get("org/gnome/desktop/wm/preferences", "button-layout", fallback="") != "':minimize,maximize,close'":
        fail("dconf button-layout must be ':minimize,maximize,close'")
    if not parser.get("org/gnome/desktop/interface", "accent-color", fallback=""):
        fail("dconf accent-color is not set")
    enabled = parser.get("org/gnome/shell", "enabled-extensions", fallback="")
    for uuid in ["arcmenu@arcmenu.com", "dash-to-dock@micxgx.gmail.com",
                 "rounded-window-corners@fxgn",
                 "user-theme@gnome-shell-extensions.gcampax.github.com"]:
        if uuid not in enabled:
            fail(f"extension not enabled in dconf: {uuid}")
    allowed = {
        "menu-layout", "position-in-panel", "menu-button-appearance",
        "menu-button-icon", "menu-button-icon-size", "override-menu-theme",
        "menu-background-color", "menu-foreground-color", "menu-border-color",
        "menu-border-width", "menu-border-radius", "menu-font-size",
        "menu-separator-color", "menu-item-hover-bg-color",
        "menu-item-hover-fg-color", "menu-item-active-bg-color",
        "menu-item-active-fg-color",
    }
    for key in parser.options("org/gnome/shell/extensions/arcmenu"):
        if key not in allowed:
            fail(f"unexpected ArcMenu key: {key}")
    ok("dconf keyfile parses and has CrowOS defaults")


def check_references() -> None:
    missing: list[str] = []

    def need(rel: str, origin: str) -> None:
        if not (ROOT / rel).exists():
            missing.append(f"{rel} (referenced by {origin})")

    # profiledef.sh file_permissions paths
    profiledef = (PROFILE / "profiledef.sh").read_text(encoding="utf-8")
    for match in re.finditer(r'\["(/[^"]+)"\]="', profiledef):
        need("iso/airootfs" + match.group(1), "profiledef.sh file_permissions")

    # Syslinux INCLUDE lines and literal boot paths
    for cfg in sorted((PROFILE / "syslinux").glob("*.cfg")):
        text = cfg.read_text(encoding="utf-8")
        for match in re.finditer(r"^\s*INCLUDE\s+(\S+)", text, re.M):
            need(f"iso/syslinux/{match.group(1)}", f"{cfg.name} INCLUDE")
        for match in re.finditer(r"^\s*(?:LINUX|INITRD)\s+(\S+)", text, re.M):
            path = match.group(1)
            if path.startswith("/boot/memtest86+") or "%" in path:
                continue
            missing.append(f"unexpected literal boot path in {cfg.name}: {path}")

    # GRUB theme path used by grub.cfg and loopback.cfg
    for cfg_name in ["grub.cfg", "loopback.cfg"]:
        text = (PROFILE / "grub" / cfg_name).read_text(encoding="utf-8")
        match = re.search(r"set theme=(\S+)", text)
        if not match:
            fail(f"{cfg_name} does not set the CrowOS theme")
        else:
            rel = "iso/grub" + match.group(1).removeprefix("/boot/grub")
            need(rel, f"{cfg_name} theme")

    # dconf URIs and paths
    dconf = (AI / "etc/dconf/db/local.d/00-crowos").read_text(encoding="utf-8")
    for match in re.finditer(r"file://(/usr/[^'\"\s]+)", dconf):
        need("iso/airootfs" + match.group(1), "dconf URI")
    for key in ["logo", "picture-uri", "picture-uri-dark"]:
        for match in re.finditer(rf"^{key}='(/[^']+)'", dconf, re.M):
            need("iso/airootfs" + match.group(1), f"dconf {key}")

    # Welcome page references
    welcome = (AI / "usr/share/crowos/welcome/index.html").read_text(encoding="utf-8")
    for match in re.finditer(r"file://(/usr/[^'\"\s)]+)", welcome):
        need("iso/airootfs" + match.group(1), "welcome page")

    # Plymouth theme and script references
    plymouth = (ROOT / "branding/plymouth/crowos.plymouth").read_text(encoding="utf-8")
    image_dir = re.search(r"^ImageDir=(\S+)", plymouth, re.M)
    script_file = re.search(r"^ScriptFile=(\S+)", plymouth, re.M)
    if not image_dir or not script_file:
        fail("crowos.plymouth must define ImageDir and ScriptFile")
    else:
        need("iso/airootfs" + script_file.group(1), "crowos.plymouth ScriptFile")
        if not (ROOT / ("iso/airootfs" + image_dir.group(1))).is_dir():
            missing.append(f"{image_dir.group(1)} (Plymouth ImageDir)")
    script = (ROOT / "branding/plymouth/crowos.script").read_text(encoding="utf-8")
    for image in re.findall(r'Image\("([^"]+)"\)', script):
        need(f"iso/airootfs/usr/share/plymouth/themes/crowos/{image}", "Plymouth script")

    # Calamares settings, module configs, branding images and locale.gen
    import yaml

    settings = yaml.safe_load((AI / "etc/calamares/settings.conf").read_text(encoding="utf-8"))
    branding = settings.get("branding")
    if not branding:
        fail("Calamares settings.conf has no branding key")
    else:
        brand_dir = AI / "etc/calamares/branding" / branding
        if not brand_dir.is_dir():
            missing.append(f"iso/airootfs/etc/calamares/branding/{branding} (branding dir)")
        desc_path = brand_dir / "branding.desc"
        if not desc_path.is_file():
            missing.append(f"iso/airootfs/etc/calamares/branding/{branding}/branding.desc")
        else:
            desc = yaml.safe_load(desc_path.read_text(encoding="utf-8"))
            val = desc.get("stylesheet")
            if not val or not (brand_dir / val).is_file():
                missing.append(f"Calamares stylesheet: {val}")
            for key, val in (desc.get("images") or {}).items():
                if val and not (brand_dir / val).is_file():
                    missing.append(f"Calamares image {key}: {val}")
            for key, val in (desc.get("style") or {}).items():
                if isinstance(val, str) and val.endswith((".png", ".svg")) and not (brand_dir / val).is_file():
                    missing.append(f"Calamares style image {key}: {val}")

    modules_dir = AI / "etc/calamares/modules"
    for inst in settings.get("instances") or []:
        cfg = inst.get("config")
        if not cfg or not (modules_dir / cfg).is_file():
            missing.append(f"Calamares instance config: {cfg}")
    for step in settings.get("sequence") or []:
        for phase in ("show", "exec"):
            for mod in step.get(phase, []) or []:
                base = mod.split("@")[0]
                if not (modules_dir / f"{base}.conf").is_file():
                    missing.append(f"Calamares module config: {base}.conf")
    locale_conf = yaml.safe_load((modules_dir / "locale.conf").read_text(encoding="utf-8"))
    need("iso/airootfs" + locale_conf.get("localeGenPath", "/etc/locale.gen"),
         "Calamares localeGenPath")

    # systemd unit ExecStart target
    unit = (AI / "etc/systemd/system/crowos-installed-cleanup.service").read_text(encoding="utf-8")
    for match in re.finditer(r"^ExecStart=(/\S+)", unit, re.M):
        need("iso/airootfs" + match.group(1), "cleanup service ExecStart")

    for item in missing:
        fail(f"referenced file missing: {item}")
    if not missing:
        ok("all files referenced by profile, GRUB, Plymouth, Syslinux, dconf, welcome page and Calamares configs exist")


def check_staged() -> None:
    required = [
        "iso/airootfs/usr/share/themes/CrowOS/index.theme",
        "iso/airootfs/usr/share/themes/CrowOS/gnome-shell/gnome-shell.css",
        "iso/airootfs/usr/share/themes/CrowOS/gtk-3.0/gtk.css",
        "iso/airootfs/usr/share/themes/CrowOS/gtk-4.0/gtk.css",
        "iso/airootfs/usr/share/plymouth/themes/crowos/crowos.plymouth",
        "iso/airootfs/usr/share/plymouth/themes/crowos/crowos.script",
        "iso/airootfs/usr/share/plymouth/themes/crowos/background.png",
        "iso/airootfs/usr/share/plymouth/themes/crowos/logo.png",
        "iso/airootfs/usr/share/backgrounds/crowos/crowos-dark.png",
        "iso/airootfs/usr/share/backgrounds/crowos/crowos-light.png",
        "iso/airootfs/usr/share/pixmaps/crowos-logo.png",
        "iso/airootfs/usr/share/pixmaps/crowos-logo-64.png",
        "iso/airootfs/usr/share/icons/hicolor/scalable/actions/crowos-symbolic.svg",
        "iso/airootfs/usr/share/icons/hicolor/256x256/apps/crowos-logo.png",
        "iso/airootfs/usr/share/gnome-shell/extensions/arcmenu@arcmenu.com/metadata.json",
        "iso/airootfs/usr/share/gnome-shell/extensions/dash-to-dock@micxgx.gmail.com/metadata.json",
        "iso/airootfs/usr/share/gnome-shell/extensions/rounded-window-corners@fxgn/metadata.json",
        "iso/grub/themes/crowos/theme.txt",
        "iso/grub/themes/crowos/background.png",
        "iso/syslinux/splash.png",
    ]
    missing = [rel for rel in required if not (ROOT / rel).exists()]
    if missing:
        fail("staged build assets missing (run render-assets.py, stage-profile.sh "
             "and fetch-extensions.sh): " + ", ".join(missing))
        return

    pins = json.loads((ROOT / "branding/extension-pins.json").read_text(encoding="utf-8"))
    for uuid, info in pins.items():
        meta = json.loads(
            (ROOT / f"iso/airootfs/usr/share/gnome-shell/extensions/{uuid}/metadata.json").read_text(
                encoding="utf-8"
            )
        )
        if meta.get("version-name") is not None:
            if info.get("version_name") and meta["version-name"] != info["version_name"]:
                fail(f"{uuid}: staged version-name {meta['version-name']} != pinned {info['version_name']}")
        elif "version" in info and meta.get("version") != info["version"]:
            fail(f"{uuid}: staged version {meta.get('version')} != pinned {info['version']}")
        if "51" not in meta.get("shell-version", []):
            fail(f"{uuid}: extension does not list GNOME Shell 51 support")
    ok("staged assets exist and extension pins match")

    for rel in [
        "branding/logo/crowos-logo.svg",
        "branding/logo/crowos-symbolic.svg",
        "branding/logo/crowos-mark.svg",
        "branding/logo/crowos-logo.png",
        "branding/logo/crowos-logo-256.png",
        "branding/logo/crowos-logo-64.png",
        "branding/wallpaper/crowos-wallpaper-dark.png",
        "branding/wallpaper/crowos-wallpaper-light.png",
    ]:
        if not (ROOT / rel).is_file():
            fail(f"branding asset missing: {rel}")
    ok("branding rendered assets present")


def main() -> int:
    check_shell()
    check_profile()
    check_references()
    check_grub_theme()
    check_yaml()
    check_json()
    check_svg()
    check_css()
    check_ini()
    check_dconf()
    check_staged()

    print(f"[verify] {len(checked)} checks passed")
    if errors:
        print(f"[verify] {len(errors)} problem(s) found:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("[verify] All static checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
