# Contributing skills

Start with the [catalog](README.md#skill-catalog). Keep one portable package per skill. Use synthetic examples that people can run without an account, private project or live service.

## Repository layout

```text
skills/
├── README.md                # Installation, catalog and a first example
├── CONTRIBUTING.md          # Authoring and validation
├── docs/                    # Reader guides, images and behavior checks
├── scripts/                 # Repository installer and validator
├── tests/                   # Package, example and installer regression tests
└── <skill-name>/
    ├── SKILL.md             # Agent entry point
    ├── agents/openai.yaml   # Optional host metadata
    ├── references/          # Guidance and small examples
    ├── scripts/             # Optional runtime helpers
    └── assets/              # Optional output resources
```

The installer selects top-level folders containing `SKILL.md` from the requested Git commit. Files in `docs/` and the repository test suite stay outside installed skills. Keep links in a package relative to that package. Link guides back to the canonical code or instructions.

## Add or change a skill

1. Match the folder name to the lowercase, hyphenated `name` in frontmatter. Write a description that tells an agent which requests should select it and which similar requests should skip it.
2. Keep `SKILL.md` concise. Link directly to the references needed for each kind of work. Include a contents list in references longer than 100 lines.
3. Keep account names, browser profiles, tokens and private examples out of packages and screenshots. Put optional host metadata in `agents/`. Use one workflow across hosts.
4. Keep only useful runtime files in the package. Put reader documentation in this repository's README or `docs/`. Add a catalog row, [two example prompts and an expected result](docs/examples.md), plus [positive and negative behavior checks](docs/skill-behavior.md).
5. Test any code or patch shown in a worked example. Use an isolated copy, include a control and record what remains untested.

If Codex's `skill-creator` is available, its initializer can create the skeleton. Adjust the installation path as needed and replace all placeholders.

```bash
python3 ~/.codex/skills/.system/skill-creator/scripts/init_skill.py my-skill \
  --path . \
  --resources references \
  --interface display_name="My Skill" \
  --interface short_description="Short human-facing description" \
  --interface default_prompt='Use $my-skill to ...'
```

## Validate skills

Run from the repository root. Quick checks use Python 3.10+. Without PyYAML the validator reports the reduced scope and skips optional UI metadata.

```bash
python3 scripts/validate_skill.py task-code-review
python3 scripts/validate_skill.py --all
```

For full checks, use a virtual environment with Git, Go and Kustomize on the path. The [CI workflow](.github/workflows/validate.yml) pins its tool versions.

```bash
python3 -m pip install -r requirements-dev.txt
python3 scripts/validate_skill.py --all --full
python3 -m unittest discover -s tests
```

Expect one `OK` line per skill. The all-skills check also checks local file links in the root guides and Markdown under `docs/`. Try the affected prompts in a fresh host session to check skill selection, delivery and output quality.

For Explainer changes, run these commands from `explainer-html/`. Rebuild with `npm run build` when changing bundled code. Commit the resulting bundle and manifest together.

```bash
npm ci --ignore-scripts
npm run check:bundle
node scripts/verify.mjs
npm test
```

Follow [browser and media checks](explainer-html/references/maintenance.md) as applicable. The [acceptance record](docs/explainer-html-acceptance.md) and [development checkpoint](docs/explainer-html-progress.md) cover earlier runs.

## Check a release

Review `git status --short --branch`, stage only the intended files and inspect `git diff --cached` and `git diff --cached --check`. Commit on a topic branch before running the installer. It reads the committed snapshot.

```bash
dest=$(mktemp -d)
rev=$(git rev-parse HEAD)
python3 scripts/install_skills.py --rev "$rev" --dest "$dest"
python3 scripts/install_skills.py --rev "$rev" --dest "$dest" --apply
python3 scripts/install_skills.py --rev "$rev" --dest "$dest"
```

Expect each package to report `unchanged` on the last run. Try the installed copy from another directory. Push the reviewed branch when authorized and open a draft pull request with the checks run and their limits.
