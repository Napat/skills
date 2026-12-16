#!/usr/bin/env python3
"""Preview or install complete skills from one local Git commit without overwriting user files."""

from __future__ import annotations

import argparse
import io
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
EXCLUDED = {"node_modules", "test-results", ".cache", ".DS_Store", "__pycache__", ".git", ".env"}


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=ROOT)


def snapshot(rev: str, names: list[str]) -> tuple[str, dict]:
    sha = git("rev-parse", "--verify", "--end-of-options", rev + "^{commit}").decode().strip()
    paths = git("ls-tree", "-r", "--name-only", "-z", sha).decode().split("\0")
    available = {p.split("/")[0] for p in paths if p.count("/") == 1 and p.endswith("/SKILL.md")}
    selected = set(names) or available
    if not selected or not selected <= available or any(not SKILL_NAME.fullmatch(n) for n in selected):
        raise ValueError("choose from " + ", ".join(sorted(available)))
    packages = {name: {} for name in sorted(selected)}
    data = git("archive", "--format=tar", sha, "--", *packages)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        for item in archive:
            parts = PurePosixPath(item.name).parts
            if not parts or parts[0] not in packages or ".." in parts or "\\" in item.name:
                raise ValueError(f"unexpected archive path {item.name}")
            if EXCLUDED.intersection(parts) or item.name.endswith(".pyc"):
                raise ValueError(f"development file tracked in release: {item.name}")
            if item.isdir():
                continue
            if not item.isfile() or len(parts) < 2:
                raise ValueError(f"unsupported archive entry {item.name}")
            rel = Path(*parts[1:])
            packages[parts[0]][rel] = (archive.extractfile(item).read(), bool(item.mode & 0o111))
    for name, files in packages.items():
        if Path("SKILL.md") not in files:
            raise ValueError(f"{name}: missing SKILL.md in archive")
    return sha, packages


def differences(folder: Path, files: dict) -> list[str]:
    """Compare names, bytes and executable bits without following links or reading extra files."""
    result = []
    seen = set()
    for root, dirs, names in os.walk(folder, followlinks=False, onerror=raise_error):
        base = Path(root)
        for name in dirs + names:
            path = base / name
            rel = path.relative_to(folder)
            if path.is_symlink():
                result.append(f"! link {rel}")
            elif path.is_dir():
                if not any(rel in item.parents for item in files):
                    result.append(f"? extra directory {rel}")
                    dirs.remove(name)
            elif rel not in files or not path.is_file():
                result.append(f"? extra {rel}")
            else:
                seen.add(rel)
                data, executable = files[rel]
                if path.read_bytes() != data or bool(path.stat().st_mode & 0o111) != executable:
                    result.append(f"~ different {rel}")
    result.extend(f"+ missing {rel}" for rel in files.keys() - seen)
    return sorted(result)


def raise_error(exc: OSError):
    raise exc


def install_missing(dest: Path, missing: dict) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    # Stage on the same filesystem, then publish each validated folder in one rename.
    with tempfile.TemporaryDirectory(dir=dest, prefix=".install-") as staging:
        for name, files in missing.items():
            source = Path(staging) / name
            for rel, (content, executable) in files.items():
                target = source / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
                target.chmod(0o755 if executable else 0o644)
            if differences(source, files):
                raise ValueError(f"staging verification failed for {name}")
        for name in missing:
            target = dest / name
            if target.is_symlink() or target.exists():
                raise FileExistsError(f"destination appeared during staging: {target}")
            (Path(staging) / name).rename(target)
            print(f"installed {target}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skills", nargs="*", help="top-level skill names, defaults to all")
    parser.add_argument("--rev", default="HEAD", help="local Git revision (default HEAD)")
    parser.add_argument("--dest", type=Path, default=Path.home() / ".agents/skills")
    parser.add_argument("--apply", action="store_true", help="only create missing skills if all checks pass")
    args = parser.parse_args()
    dest = args.dest.expanduser().absolute()
    try:
        sha, packages = snapshot(args.rev, args.skills)
        print(f"{'apply' if args.apply else 'dry run'} {sha} -> {dest}")
        if dest.is_symlink() or (dest.exists() and not dest.is_dir()):
            raise ValueError(f"expected a real destination directory: {dest}")
        missing, conflicts = {}, False
        for name, files in packages.items():
            target = dest / name
            if target.is_symlink() or (target.exists() and not target.is_dir()):
                print(f"conflict {name}: link or non-directory")
                conflicts = True
            elif not target.exists():
                print(f"new {name} ({len(files)} files)")
                missing[name] = files
            elif diff := differences(target, files):
                print(f"conflict {name} ({len(diff)} differences)")
                for line in diff:
                    print(f"  {line}")
                conflicts = True
            else:
                print(f"unchanged {name}")
        if conflicts:
            print("No changes. Preserve customizations and move previous copies outside discovery before retrying.")
            return 2
        if args.apply and missing:
            install_missing(dest, missing)
        return 0
    except (ValueError, OSError, subprocess.CalledProcessError, tarfile.TarError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
