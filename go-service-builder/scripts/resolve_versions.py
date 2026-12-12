#!/usr/bin/env python3
"""Resolve the latest stable Go patch and a verified matching Alpine image pair."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
import re
import sys
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

GO_DOWNLOADS_URL = "https://go.dev/dl/?mode=json"
ALPINE_RELEASES_URL = "https://alpinelinux.org/releases.json"
DOCKER_TAGS_URL = "https://hub.docker.com/v2/namespaces/library/repositories/{repo}/tags"


def fetch_json(url: str, timeout: float) -> Any:
    request = Request(url, headers={"User-Agent": "go-service-builder/2"})
    with urlopen(request, timeout=timeout) as response:
        return json.load(response)


def numeric_version(version: str) -> tuple[int, ...]:
    return tuple(map(int, version.split(".")))


def go_release(timeout: float) -> dict[str, str]:
    releases = fetch_json(GO_DOWNLOADS_URL, timeout)
    versions = [
        item["version"][2:] for item in releases
        if item.get("stable") is True and re.fullmatch(r"go\d+\.\d+\.\d+", item.get("version", ""))
    ]
    if not versions:
        raise RuntimeError("no stable Go patch found")
    patch = max(versions, key=numeric_version)
    return {"version": patch, "module_go": patch.rsplit(".", 1)[0], "source": GO_DOWNLOADS_URL}


def alpine_release(timeout: float) -> dict[str, str]:
    feed = fetch_json(ALPINE_RELEASES_URL, timeout)
    stable = feed.get("latest_stable", "")
    if not re.fullmatch(r"v\d+\.\d+", stable):
        raise RuntimeError("no stable Alpine branch found")
    return {"version": stable[1:], "source": ALPINE_RELEASES_URL}


def docker_tags(repo: str, prefix: str, timeout: float) -> list[str]:
    tags = []
    for page in range(1, 6):
        query = urlencode({"page_size": 100, "page": page, "name": prefix})
        data = fetch_json(f"{DOCKER_TAGS_URL.format(repo=repo)}?{query}", timeout)
        tags.extend(item["name"] for item in data["results"] if item["name"].startswith(prefix))
        if not data.get("next"):
            return tags
    raise RuntimeError("incomplete tag listing after five pages")


def choose_golang_alpine_tag(go_patch: str, alpine_minor: str, timeout: float) -> dict[str, Any]:
    prefix = f"{go_patch}-alpine"
    tags = docker_tags("golang", prefix, timeout)
    branches = {tag[len(prefix):] for tag in tags if re.fullmatch(re.escape(prefix) + r"\d+\.\d+", tag)}
    for branch in sorted(branches, key=numeric_version, reverse=True):
        if numeric_version(branch) > numeric_version(alpine_minor):
            continue
        url = f"{DOCKER_TAGS_URL.format(repo='alpine')}/{branch}"
        try:
            runtime = fetch_json(url, timeout)
        except HTTPError as exc:
            exc.close()
            if exc.code == 404:
                continue
            raise
        if runtime.get("name") != branch:
            raise RuntimeError("unexpected Docker Hub runtime tag response")
        result = {
            "tag": prefix + branch,
            "source": "https://hub.docker.com/_/golang",
            "matched_exact_alpine": branch == alpine_minor,
            "available_matching_tags": sorted(tags),
        }
        if branch != alpine_minor:
            result["warning"] = f"Alpine {alpine_minor} unavailable for both images, using {branch}"
        return result
    raise RuntimeError(f"no verified matching Alpine builder and runtime tags for Go {go_patch}")


def resolve(timeout: float) -> dict[str, Any]:
    go = go_release(timeout)
    alpine = alpine_release(timeout)
    builder = choose_golang_alpine_tag(go["version"], alpine["version"], timeout)
    branch = builder["tag"].split("-alpine", 1)[1]
    return {
        "resolved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "go": go,
        "alpine": alpine,
        "images": {
            "builder": {"image": f"golang:{builder['tag']}", **builder},
            "runtime": {
                "image": f"alpine:{branch}", "tag": branch,
                "source": f"{DOCKER_TAGS_URL.format(repo='alpine')}/{branch}",
            },
        },
        "policy": {"write_latest": False, "prefer_small_runtime": "alpine"},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=20.0, help="HTTP timeout per request in seconds")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("timeout must be finite and positive")
    try:
        print(json.dumps(resolve(args.timeout), indent=2, sort_keys=True))
    except (OSError, RuntimeError, KeyError, TypeError, ValueError, AttributeError) as exc:
        if isinstance(exc, HTTPError):
            exc.close()
        print(f"resolve_versions.py: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
