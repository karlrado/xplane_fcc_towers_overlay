#!/usr/bin/env python3
"""Download, extract, and install the latest FCC Towers overlay for X-Plane.

Fetches the latest release from GitHub, unzips it, and replaces the
FCC_Towers folder in the X-Plane Custom Scenery directory.
"""

import json
import os
import platform
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

REPO = "karlrado/xplane_fcc_towers_overlay"
API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
FOLDER_NAME = "FCC_Towers"


def get_xplane_dir() -> Path:
    """Return the X-Plane installation directory for the current OS."""
    if platform.system() == "Windows":
        return Path("C:/X-Plane 12")
    elif platform.system() == "Linux":
        return Path.home() / "X-Plane 12"
    else:
        sys.exit(f"Unsupported operating system: {platform.system()}")


def get_latest_release_zip() -> tuple[str, str]:
    """Return (release_tag, download_url) of the latest release's zip asset."""
    req = urllib.request.Request(API_URL, headers={"User-Agent": "fcc-towers-installer"})
    with urllib.request.urlopen(req) as resp:
        release = json.load(resp)

    tag = release["tag_name"]
    for asset in release.get("assets", []):
        if asset["name"].endswith(".zip"):
            return tag, asset["browser_download_url"]

    sys.exit(f"No zip asset found in latest release ({tag})")


def print_week_over_week(dest: Path) -> None:
    """Print the week-over-week summary lines from BUILD_INFO.txt."""
    build_info = dest / "BUILD_INFO.txt"
    try:
        lines = build_info.read_text(encoding="utf-8").splitlines()
    except OSError:
        print("Warning: could not read BUILD_INFO.txt")
        return

    for i, line in enumerate(lines):
        if "Week-over-week" in line:
            print()
            print(line)
            for follow in lines[i + 1:i + 3]:
                print(follow)
            return

    print("Warning: no week-over-week summary found in BUILD_INFO.txt")


def main() -> None:
    print("[1/5] Checking X-Plane installation...")
    xplane_dir = get_xplane_dir()
    custom_scenery = xplane_dir / "Custom Scenery"

    if not xplane_dir.is_dir():
        sys.exit(f"X-Plane installation directory not found: {xplane_dir}")
    if not custom_scenery.is_dir():
        sys.exit(f"Custom Scenery directory not found: {custom_scenery}")
    print(f"      Found {xplane_dir}")

    print("[2/5] Fetching latest release info...")
    tag, url = get_latest_release_zip()
    print(f"      Latest release: {tag}")

    print("[3/5] Downloading release zip...")
    with tempfile.TemporaryDirectory(prefix="fcc_towers_") as tmp_dir:
        tmp = Path(tmp_dir)
        zip_path = tmp / "release.zip"

        urllib.request.urlretrieve(url, zip_path)
        print(f"      Downloaded {(zip_path.stat().st_size / 1e6):.1f} MB")

        print("[4/5] Extracting...")
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(tmp)

        src = tmp / FOLDER_NAME
        if not src.is_dir():
            sys.exit(f"Expected folder '{FOLDER_NAME}' not found in the downloaded zip")

        dest = custom_scenery / FOLDER_NAME
        if dest.exists():
            print(f"      Removing existing {dest}")
            shutil.rmtree(dest)

        print("[5/5] Installing...")
        shutil.copytree(src, dest)
        print(f"      Installed to {dest}")

    print_week_over_week(dest)
    print("Installation complete.")


if __name__ == "__main__":
    main()