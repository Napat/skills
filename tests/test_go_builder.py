"""Run the examples published in the skill. No registry, cluster or private data needed."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import runpy
import shlex
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlparse
import zipfile

import yaml

SKILL = Path(__file__).resolve().parents[1] / "go-service-builder"
RESOLVER = runpy.run_path(str(SKILL / "scripts/resolve_versions.py"))


class VersionTests(unittest.TestCase):
    def test_stable_only_and_highest_shared_branch(self):
        def fake(url, timeout):
            if url.startswith("https://go.dev/"):
                return [{"version": "go1.28rc1"}, {"version": "go1.28.0", "stable": False},
                        {"version": "go1.27.5", "stable": True}]
            if url.startswith("https://alpinelinux.org/"):
                return {"latest_stable": "v3.25", "upcoming": "3.26.0"}
            if "/golang/" in url:
                query = parse_qs(urlparse(url).query)
                if query["page"] == ["1"]:
                    return {"results": [{"name": "1.27.5-alpine3.26"}, {"name": "1.27.5-alpine"}], "next": "more"}
                return {"results": [{"name": "1.27.5-alpine3.25"}, {"name": "1.27.5-alpine3.24"}]}
            self.assertIn("/alpine/tags/", url)
            if url.endswith("/3.25"):
                raise HTTPError(url, 404, "missing", {}, None)
            return {"name": "3.24"}

        resolve = RESOLVER["resolve"]
        with patch.dict(resolve.__globals__, {"fetch_json": fake}):
            result = resolve(1)
        self.assertEqual(result["go"]["module_go"], "1.27")
        self.assertEqual(result["images"]["builder"]["image"], "golang:1.27.5-alpine3.24")
        self.assertEqual(result["images"]["runtime"]["image"], "alpine:3.24")
        self.assertIn("warning", result["images"]["builder"])

    def test_no_floating_fallback_or_silent_network_errors(self):
        choose = RESOLVER["choose_golang_alpine_tag"]
        with patch.dict(choose.__globals__, {"docker_tags": lambda *_: ["1.27.5-alpine"]}):
            with self.assertRaises(RuntimeError):
                choose("1.27.5", "3.25", 1)
        for exc in (TimeoutError(), HTTPError("url", 429, "slow down", {}, None)):
            def fail(*args):
                raise exc
            with patch.dict(choose.__globals__, {"docker_tags": lambda *_: ["1.27.5-alpine3.25"],
                                               "fetch_json": fail}):
                with self.assertRaises(type(exc)):
                    choose("1.27.5", "3.25", 1)

    def test_malformed_or_prerelease_feed_stops(self):
        for fn, data in [("go_release", [{"version": "go1.28rc1"}]),
                         ("alpine_release", {"latest_stable": "edge", "next": "3.99"})]:
            func = RESOLVER[fn]
            with patch.dict(func.__globals__, {"fetch_json": lambda *_: data}):
                with self.assertRaises(RuntimeError):
                    func(1)


@unittest.skipUnless(shutil.which("kustomize"), "kustomize required")
class ManifestTests(unittest.TestCase):
    def test_documented_examples(self):
        guide = (SKILL / "references/kustomize-patterns.md").read_text()
        blocks = re.findall(r"```yaml\n(.*?)```", guide, re.S)
        self.assertEqual(len(blocks), 8)
        for kind in ("CronJob", "Deployment"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                def write(name, text):
                    path = root / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    for key, value in {"service-name": "sample", "registry": "example.invalid",
                                       "cron-expression": "1 17 * * *", "Deployment-or-CronJob": kind,
                                       "pinned-image-tag-or-commit-sha": "1.2.3"}.items():
                        text = text.replace(f"<{key}>", value)
                    path.write_text(text)

                batch = kind == "CronJob"
                write("base/kustomization.yaml", blocks[int(batch)])
                if batch:
                    write("base/resources/cronjob.yaml", blocks[4])
                else:
                    write("base/resources/deployment.yaml", blocks[2])
                    write("base/resources/service.yaml", blocks[3])
                for stage in ["base", "overlays/sit", "overlays/uat", "overlays/prd"]:
                    write(stage + "/configs/config.yaml", "name: sample\n")
                    write(stage + "/configs/config.env", "APP_ENV=" + stage.split("/")[-1] + "\n")
                    write(stage + "/secrets/secret.env", "EXAMPLE=placeholder\n")
                    if stage != "base":
                        write(stage + "/kustomization.yaml", blocks[5])
                        write(stage + "/patches/set_resources.yaml", blocks[7 if batch else 6])
                    output = subprocess.check_output(["kustomize", "build", str(root / stage)])
                    docs = list(yaml.safe_load_all(output))
                    identities = {(d["kind"], d["metadata"]["name"]) for d in docs}
                    self.assertEqual(("Service", "sample") in identities, not batch)
                    spec = next(d["spec"] for d in docs if d["kind"] == kind)
                    if batch:
                        self.assertEqual(spec.get("timeZone"), "Asia/Bangkok")
                        self.assertEqual(spec["schedule"], "1 17 * * *")
                        spec = spec["jobTemplate"]["spec"]
                    pod = spec["template"]["spec"]
                    container = pod["containers"][0]
                    self.assertIn(("ConfigMap", pod["volumes"][0]["configMap"]["name"]), identities)
                    for ref, resource in [("configMapRef", "ConfigMap"), ("secretRef", "Secret")]:
                        self.assertIn((resource, next(v[ref]["name"] for v in container["envFrom"] if ref in v)), identities)
                    tag = "TAG" if stage == "base" else "1.2.3"
                    self.assertEqual(container["image"], "example.invalid/sample:" + tag)


@unittest.skipUnless(shutil.which("go"), "Go required")
class GoBuildTests(unittest.TestCase):
    def test_multifile_module_with_and_without_sum(self):
        guide = (SKILL / "references/code-patterns.md").read_text()
        recipe = guide.split("```dockerfile\n")[1].split("```")[0]
        build = next(shlex.split(line.split("go build ")[1]) for line in recipe.splitlines() if "go build " in line)
        self.assertIn("go run -race ./app/cmd\n", guide)
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            pkg = root / "app/cmd"
            pkg.mkdir(parents=True)
            (pkg / "main.go").write_text("package main\nfunc main(){hello()}\n")
            (pkg / "hello.go").write_text("package main\nfunc hello(){}\n")
            (root / "go.mod").write_text("module example.invalid/app\n\ngo 1.22\n")
            proxy = root / "proxy/example.invalid/helper/@v"
            proxy.mkdir(parents=True)
            mod = "module example.invalid/helper\n\ngo 1.22\n"
            (proxy / "v1.0.0.mod").write_text(mod)
            (proxy / "v1.0.0.info").write_text(json.dumps({"Version": "v1.0.0", "Time": "2025-01-01T00:00:00Z"}))
            with zipfile.ZipFile(proxy / "v1.0.0.zip", "w") as z:
                z.writestr("example.invalid/helper@v1.0.0/go.mod", mod)
                z.writestr("example.invalid/helper@v1.0.0/helper.go", "package helper\nfunc Hello(){}\n")
            env = dict(os.environ, GOENV="off", GOWORK="off", GOTOOLCHAIN="local", GOPRIVATE="",
                       GOPROXY=(root / "proxy").as_uri(), GOSUMDB="off", GOMODCACHE=str(root / "modules"),
                       CGO_ENABLED="0", GOOS="linux")
            for dep in [False, True]:
                if dep:
                    (root / "go.mod").write_text((root / "go.mod").read_text() + "\nrequire example.invalid/helper v1.0.0\n")
                    (pkg / "hello.go").write_text('package main\nimport "example.invalid/helper"\nfunc hello(){helper.Hello()}\n')
                subprocess.run(["go", "mod", "tidy"], cwd=root, env=env, check=True)
                self.assertEqual((root / "go.sum").exists(), dep)
                subprocess.run(["go", "build", *build], cwd=root, env=env, check=True)
                self.assertTrue((root / "main").is_file())
