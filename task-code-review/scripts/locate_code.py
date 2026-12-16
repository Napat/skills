"""Locate a literal fragment in committed UTF-8 source without checking out a branch."""

import argparse
import json
import os
import re
import subprocess
import sys
from urllib.parse import quote


def git(*args):
    return subprocess.check_output(
        ["git", "--no-pager", *args],
        env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1"),
        stderr=subprocess.PIPE,
    )


def commit(revision):
    return git("rev-parse", "--verify", "--end-of-options", revision + "^{commit}").decode().strip()


def changed_lines(base, head, path, side, start, end):
    """Compare blobs across renames. Only report lines in the matched fragment."""
    raw = git("diff", "--no-relative", "--no-ext-diff", "--no-textconv", "--raw",
              "--no-abbrev", "--find-renames", "-z", base, head)
    entries = iter(raw.rstrip(b"\0").split(b"\0") if raw else [])
    for entry in entries:
        _, _, old, new, status = entry.split()
        left = next(entries)
        right = next(entries) if status[:1] in (b"R", b"C") else left
        if (left if side == "LEFT" else right) != path.encode("utf-8"):
            continue
        if status in (b"A", b"D"):
            return list(range(start, end + 1))
        if status[:1] not in (b"R", b"M") or old == new:
            return []
        diff = git("diff", "--no-ext-diff", "--no-textconv", "--no-color", "-U0",
                   "--inter-hunk-context=0", old.decode(), new.decode())
        found = []
        for match in re.finditer(rb"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", diff, re.M):
            pos, count = match.group(1, 2) if side == "LEFT" else match.group(3, 4)
            found.extend(range(max(start, int(pos)), min(end + 1, int(pos) + int(count or 1))))
        return found
    return []


def locate(args):
    path = args.path
    if any(p in ("", ".", "..") for p in path.split("/")) or "\n" in path or "\r" in path:
        raise ValueError("use a repository-relative file path")
    if (args.side == "LEFT" or args.inline) and not args.diff_base:
        raise ValueError("LEFT and --inline require --diff-base (the actual old side of the PR diff)")
    head = commit(args.head)
    base = commit(args.diff_base) if args.diff_base else None
    sha = base if args.side == "LEFT" else head
    data = git("cat-file", "blob", sha + ":" + path)
    if b"\0" in data:
        raise ValueError("binary file")
    lines = data.decode("utf-8").replace("\r\n", "\n").removesuffix("\n").split("\n")
    text = args.text if args.text is not None else sys.stdin.read()
    text = text.replace("\r\n", "\n").strip("\n")
    if not text.strip():
        raise ValueError("provide a literal snippet with --text or on stdin")
    parts = text.split("\n")
    hits = [i for i, line in enumerate(lines, 1)
            if (args.at is None or args.at == i) and parts[0] in line
            and text in "\n".join(lines[i - 1:i - 1 + len(parts)])]
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} matches. Check the revision and path, add context or verify with --at LINE")
    start = hits[0]
    end = start + len(parts) - 1
    result = dict(sha=sha, path=path, side=args.side, start=start, end=end)
    if base:
        result["changed_lines"] = changed_lines(base, head, path, args.side, start, end)
        if args.inline and not result["changed_lines"]:
            raise ValueError("no changed line here on the selected side. Use a source link or check the diff")
    if args.github:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.github, re.ASCII) or any(
            p in (".", "..") for p in args.github.split("/")
        ):
            raise ValueError("--github expects OWNER/REPO")
        anchor = f"L{start}" + (f"-L{end}" if end != start else "")
        result["url"] = f"https://github.com/{args.github}/blob/{sha}/{quote(path)}#{anchor}"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("head", help="reviewed commit")
    parser.add_argument("path", help="repository-relative source path on the selected side")
    parser.add_argument("--text", help="literal code, otherwise read stdin")
    parser.add_argument("--at", type=int, help="require this 1-based starting line")
    parser.add_argument("--diff-base", help="exact old-side commit, usually the PR merge base")
    parser.add_argument("--side", choices=["LEFT", "RIGHT"], default="RIGHT")
    parser.add_argument("--inline", action="store_true", help="require a changed line in the selected range")
    parser.add_argument("--github", help="verified OWNER/REPO on github.com, for a local permalink")
    args = parser.parse_args()
    if args.text is None and sys.stdin.isatty():
        parser.error("pass --text or pipe a snippet")
    try:
        print(json.dumps(locate(args), ensure_ascii=False))
    except subprocess.CalledProcessError:
        parser.error("Git could not read the specified revisions, file or diff. Verify the local repository")
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
