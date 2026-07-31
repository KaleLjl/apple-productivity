#!/usr/bin/env python3
"""Repair EventKit permission prompting for mcp-server-apple-events on macOS."""

from __future__ import annotations

import argparse
import json
import os
import plistlib
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


BUNDLE_ID = "com.mcp.apple-reminders.eventkitcli"
PACKAGE_NAME = "mcp-server-apple-events"
LSREGISTER = Path(
    "/System/Library/Frameworks/CoreServices.framework/Frameworks/"
    "LaunchServices.framework/Support/lsregister"
)


def run(command: list[str], cwd: Path | None = None) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def validate_package(path: Path) -> Path:
    package_json = path / "package.json"
    required = [
        package_json,
        path / "scripts" / "build-swift.mjs",
        path / "src" / "swift" / "Info.plist",
        path / "src" / "swift" / "EventKitCLI.swift",
    ]
    missing = [str(item) for item in required if not item.exists()]
    if missing:
        raise ValueError("Not a complete mcp-server-apple-events package: " + ", ".join(missing))
    metadata = json.loads(package_json.read_text(encoding="utf-8"))
    if metadata.get("name") != PACKAGE_NAME:
        raise ValueError(f"Expected package {PACKAGE_NAME!r}, found {metadata.get('name')!r}")
    return path.resolve()


def discover_package() -> Path:
    cache_result = subprocess.run(
        ["npm", "config", "get", "cache"],
        check=True,
        capture_output=True,
        text=True,
    )
    cache = Path(cache_result.stdout.strip()).expanduser()
    candidates = list(cache.glob(f"_npx/*/node_modules/{PACKAGE_NAME}/package.json"))
    if not candidates:
        raise FileNotFoundError(
            "No cached mcp-server-apple-events installation found. Start the plugin once, "
            "or pass --package-dir explicitly."
        )
    newest = max(candidates, key=lambda item: item.stat().st_mtime)
    return validate_package(newest.parent)


def backup_current(package_dir: Path) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_dir = package_dir / ".codex-backups" / timestamp
    backup_dir.mkdir(parents=True, exist_ok=False)
    binary = package_dir / "bin" / "EventKitCLI"
    app_bundle = package_dir / "bin" / "EventKitCLI.app"
    if binary.exists():
        shutil.copy2(binary, backup_dir / "EventKitCLI")
    if app_bundle.exists():
        shutil.copytree(app_bundle, backup_dir / "EventKitCLI.app")
    return backup_dir


def create_app_bundle(package_dir: Path) -> None:
    bin_dir = package_dir / "bin"
    binary = bin_dir / "EventKitCLI"
    app_bundle = bin_dir / "EventKitCLI.app"
    contents = app_bundle / "Contents"
    app_binary = contents / "MacOS" / "EventKitCLI"

    if app_bundle.exists():
        shutil.rmtree(app_bundle)
    app_binary.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(binary), str(app_binary))

    source_plist = package_dir / "src" / "swift" / "Info.plist"
    with source_plist.open("rb") as handle:
        info = plistlib.load(handle)
    info.pop("LSBackgroundOnly", None)
    info["CFBundleIdentifier"] = BUNDLE_ID
    info["CFBundleExecutable"] = "EventKitCLI"
    with (contents / "Info.plist").open("wb") as handle:
        plistlib.dump(info, handle)

    run(
        [
            "codesign",
            "--force",
            "--deep",
            "--sign",
            "-",
            "--identifier",
            BUNDLE_ID,
            str(app_bundle),
        ]
    )

    wrapper = """#!/bin/sh

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
APP_PATH="$SCRIPT_DIR/EventKitCLI.app"
TEMP_DIR=$(/usr/bin/mktemp -d "${TMPDIR:-/tmp}/eventkitcli.XXXXXX")
STDOUT_FILE="$TEMP_DIR/stdout"
STDERR_FILE="$TEMP_DIR/stderr"

cleanup() {
  /bin/rm -rf "$TEMP_DIR"
}
trap cleanup EXIT HUP INT TERM

OPEN_STATUS=0
/usr/bin/open -n -W --stdout "$STDOUT_FILE" --stderr "$STDERR_FILE" "$APP_PATH" --args "$@" || OPEN_STATUS=$?

if [ -s "$STDOUT_FILE" ]; then
  /bin/cat "$STDOUT_FILE"
fi
if [ -s "$STDERR_FILE" ]; then
  /bin/cat "$STDERR_FILE" >&2
fi

exit "$OPEN_STATUS"
"""
    binary.write_text(wrapper, encoding="utf-8")
    binary.chmod(0o755)

    run([str(LSREGISTER), "-f", str(app_bundle)])
    run(["tccutil", "reset", "Reminders", BUNDLE_ID])
    run(["tccutil", "reset", "Calendar", BUNDLE_ID])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package-dir", type=Path, help="Path to mcp-server-apple-events")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply the repair. Without this flag, only show the detected package and plan.",
    )
    args = parser.parse_args()

    if sys.platform != "darwin":
        parser.error("This repair is available only on macOS.")

    package_dir = validate_package(args.package_dir) if args.package_dir else discover_package()
    metadata = json.loads((package_dir / "package.json").read_text(encoding="utf-8"))
    print(f"Detected {PACKAGE_NAME} {metadata.get('version')} at {package_dir}")

    if not args.apply:
        print("Dry run only. Re-run with --apply after the user explicitly authorizes the repair.")
        return 0

    backup_dir = backup_current(package_dir)
    print(f"Backup created at {backup_dir}")
    run(["node", "scripts/build-swift.mjs"], cwd=package_dir)
    create_app_bundle(package_dir)
    print("Repair complete. Trigger read-only Reminders and Calendar calls and accept both prompts.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Repair failed: {error}", file=sys.stderr)
        raise SystemExit(1)
