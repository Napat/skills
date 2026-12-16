#!/usr/bin/env python3
"""Check portable skill metadata and local Markdown references."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

try:
    import yaml
except ImportError:
    yaml = None


NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
LINK_RE = re.compile(r"\[[^\]\n]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
INSTALL = "install requirements-dev.txt for full YAML validation"


if yaml is not None:
    class UniqueLoader(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            seen = set()
            for key_node, _ in node.value:
                key = self.construct_object(key_node, deep=deep)
                line = key_node.start_mark.line + 1
                if not isinstance(key, str):
                    raise ValueError(f"non-string key at YAML line {line}")
                if key in seen:
                    raise ValueError(f"duplicate key {key!r} at YAML line {line}")
                seen.add(key)
            return super().construct_mapping(node, deep=deep)


def basic_fields(text: str) -> dict:
    """Support simple single-line metadata without treating this as a YAML parser."""
    result = {}
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([\w-]+):[ \t]+(.+)", line)
        if not match:
            raise ValueError(f"unsupported field at line {i}, {INSTALL}")
        key, value = match.groups()
        value = value.strip()
        if key in result:
            raise ValueError(f"duplicate key {key!r} at line {i}")
        if value.startswith(("'", '"')) and value.endswith(value[0]) and len(value) >= 2:
            value = value[1:-1]
        elif value.startswith(tuple("'\"|>[{&*!")) or ": " in value:
            raise ValueError(f"complex value at line {i}, {INSTALL}")
        result[key] = value
    return result


def read_mapping(text: str) -> dict:
    if yaml is None:
        return basic_fields(text)
    try:
        data = yaml.load(text, Loader=UniqueLoader)
    except yaml.YAMLError as exc:
        raise ValueError(str(exc)) from exc
    if not isinstance(data, dict):
        raise ValueError("expected a YAML mapping")
    return data


def parse_frontmatter(text: str) -> dict:
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("missing opening or closing --- frontmatter marker")
    return read_mapping("\n".join(lines[1:lines.index("---", 1)]))


def ui_errors(path: Path, name: str) -> list[str]:
    data = read_mapping(path.read_text(encoding="utf-8"))
    errors = []
    interface = data.get("interface", {})
    if not isinstance(interface, dict):
        errors.append("interface must be a mapping")
    else:
        for key in ("display_name", "short_description", "default_prompt"):
            if key in interface and (not isinstance(interface[key], str) or not interface[key].strip()):
                errors.append(f"interface.{key} must be non-empty text")
        prompt = interface.get("default_prompt")
        if isinstance(prompt, str) and not re.search(r"\$" + re.escape(name) + r"(?![\w-])", prompt):
            errors.append(f"default_prompt must mention ${name}")
    policy = data.get("policy", {})
    if not isinstance(policy, dict) or not isinstance(policy.get("allow_implicit_invocation", True), bool):
        errors.append("expected boolean policy.allow_implicit_invocation")
    return errors


def link_errors(file: Path, root: Path) -> list[str]:
    errors = []
    fence = None
    for i, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
        marker = re.match(r"^\s*(~{3,}|\x60{3,})", line)
        if marker:
            if not fence:
                fence = marker[1]
            elif marker[1].startswith(fence) and not line.strip()[len(marker[1]):]:
                fence = None
            continue
        if fence:
            continue
        for raw in LINK_RE.findall(re.sub(r"\x60[^\x60]+\x60", "", line)):
            target = unquote(raw.split("#", 1)[0].strip("<>"))
            if not target or re.match(r"^(https?://|mailto:)", target):
                continue
            resolved = (file.parent / target).resolve()
            if not resolved.is_relative_to(root) or not resolved.exists():
                errors.append(f"{file.relative_to(root)}:{i}: broken or non-portable link {raw}")
    return errors


def repository_link_errors(root: Path) -> list[str]:
    """Reader guides can link across packages. Each installed skill must stand alone."""
    root = root.resolve()
    guides = [root / "README.md", root / "CONTRIBUTING.md", *sorted((root / "docs").rglob("*.md"))]
    return [error for guide in guides if guide.is_file() for error in link_errors(guide, root)]


def validate(skill_path: Path) -> list[str]:
    root = skill_path.resolve()
    main = root / "SKILL.md"
    if not main.is_file():
        return [f"missing {main}"]
    try:
        data = parse_frontmatter(main.read_text(encoding="utf-8"))
    except ValueError as exc:
        return [f"SKILL.md: {exc}"]
    name, desc = data.get("name"), data.get("description")
    errors = []
    if not isinstance(name, str) or len(name) > 64 or not NAME_RE.fullmatch(name):
        errors.append("expected a lowercase hyphenated name of 1–64 characters")
    if name != root.name:
        errors.append(f"folder {root.name!r} must match skill name {name!r}")
    if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
        errors.append("expected a description of 1–1024 characters")
    ui = root / "agents/openai.yaml"
    if ui.exists() and yaml is not None:
        try:
            errors.extend(f"agents/openai.yaml: {err}" for err in ui_errors(ui, root.name))
        except (OSError, ValueError) as exc:
            errors.append(f"agents/openai.yaml: {exc}")
    if (root / "README.md").exists():
        errors.append("keep human documentation in the repository root")
    for doc in [main, *sorted((root / "references").rglob("*.md")), *root.glob("*NOTICES.md")]:
        errors.extend(link_errors(doc, root))
    return errors


def discover_skill_paths(root: Path) -> list[Path]:
    return sorted(p for p in root.iterdir() if not p.name.startswith(".") and (p / "SKILL.md").is_file())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("skill_path", nargs="?", type=Path)
    target.add_argument("--all", action="store_true")
    parser.add_argument("--full", action="store_true", help="require PyYAML and check optional UI metadata")
    args = parser.parse_args()
    if yaml is None:
        if args.full:
            parser.error(INSTALL)
        print(f"WARNING: basic fields and links only, UI metadata skipped. Please {INSTALL}.", file=sys.stderr)
    root = Path(__file__).resolve().parents[1]
    paths = discover_skill_paths(root) if args.all else [args.skill_path]
    if not paths:
        parser.error("no skills found")
    errors = repository_link_errors(root) if args.all else []
    for path in paths:
        problems = validate(path)
        if not problems:
            print(f"OK: {path.name}")
        errors.extend(f"{path.name}: {err}" for err in problems)
    for msg in errors:
        print(f"ERROR: {msg}", file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
