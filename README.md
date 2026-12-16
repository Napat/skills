# Napat Agent Skills

Five skills for writing specs, building Go services, reviewing changes, explaining behavior and handing work to the next developer. Each folder works on its own.

[Install](#install-skills) · [Thai and English examples](docs/examples.md) · [Review walkthrough](docs/task-code-review.md) · [Supported hosts](#supported-hosts) · [Other projects](#recommended-skills)

## Skill Catalog

| I want to… | Skill | Start here |
| --- | --- | --- |
| Check a PR against a ticket and replay earlier findings | [task-code-review](task-code-review/SKILL.md) | [Review guide](docs/task-code-review.md) · [Thai review with a tested patch](task-code-review/references/examples/order-review.md) |
| Draft or check an API contract or a batch spec | [confluence-spec-manager](confluence-spec-manager/SKILL.md) | [Try a schema review](docs/examples.md#confluence-spec-manager) · [Usage guide](confluence-spec-manager/references/usage-guide.md) |
| Create a Go service, Kustomize manifests or both | [go-service-builder](go-service-builder/SKILL.md) | [Try a CronJob](docs/examples.md#go-service-builder) · [Usage guide](go-service-builder/references/usage-guide.md) |
| Explain a system with offline diagrams, captions or video | [explainer-html](explainer-html/SKILL.md) | [Render an example](#explainer-html) · [Source examples](explainer-html/examples/) |
| Create, refresh or audit a project handoff | [handoff-pack](handoff-pack/SKILL.md) | [Try a handoff](docs/examples.md#handoff-pack) · [Document template](handoff-pack/references/handoff-template.md) |

## Install Skills

Start in a Git checkout of [Napat/skills](https://github.com/Napat/skills) with Python 3.10+ and Git. When trying a pull request, check out its branch first. The [installer](scripts/install_skills.py) reads committed files from the chosen revision. Local edits and untracked files stay out of the package.

Preview one skill for Codex or Gemini CLI. Choose another [destination](#supported-hosts) if needed.

```bash
rev=$(git rev-parse HEAD)
dest="$HOME/.agents/skills"
python3 scripts/install_skills.py task-code-review --rev "$rev" --dest "$dest"
```

Check the printed SHA, package and destination. Run this in the same shell to install that exact snapshot.

```bash
python3 scripts/install_skills.py task-code-review --rev "$rev" --dest "$dest" --apply
```

- Omit the skill name to select all packages at that commit. Use a fresh directory as `--dest` to stage a copy for import.
- A repeat install reports `unchanged`. A conflict stops the whole selection before any files are installed. [How to update or roll back](#update-an-existing-installation).
- Check for existing copies in project and user directories first. Use one discovery location per client, then reload the host if needed.

## Use Skills

The prompts here use Codex syntax. Choose the matching invocation for your host. In Gemini CLI or Antigravity you can ask for a skill by name.

| Task | ChatGPT | Codex | Claude Code |
| --- | --- | --- | --- |
| Compare a PR with a ticket | `@task-code-review` | `$task-code-review` | `/task-code-review` |
| Prepare a handoff | `@handoff-pack` | `$handoff-pack` | `/handoff-pack` |

```text
ใช้ $task-code-review รีวิว PR นี้เทียบกับเกณฑ์ใน Jira และคอมเมนต์ล่าสุด
แยกว่ามีอะไรต้องแก้ก่อน merge กับอะไรต้องตรวจเพิ่มก่อนปิดงาน สรุปในแชต
```

```text
Use $task-code-review to compare the attached diff with the acceptance criteria.
Recheck the previous findings and keep the review in chat.
```

[See prompts and expected results for every skill](docs/examples.md).

## Task Code Review

**Why did a correct total change back?** In this fictional order, two items now cost 45 baht each. At step 3 a worker overwrites the new total of 90 with 80. The candidate computes the total from the current row at write time.

[![Two timelines for order 7. Step 3 writes 80 using the old price on the left and 90 using the current price on the right.](docs/images/order-totals.png)](docs/task-code-review.md)

[Run the example locally](docs/task-code-review.md#replay-the-example) with Python, SQLite and Git. The test applies the exact diff from the [review comment](task-code-review/references/examples/order-review.md) to a temporary copy. It reads the result **before a retry** can hide the bug.

A plain review stays in chat. Ask for a pending review to save drafts for your approval. If the account, commit or draft action cannot be verified, the affected text stays in chat. Supply any browser profile in the request. The package carries no personal account settings.

## Explainer HTML

With Node.js 22+ and a shell, turn the same order into a captioned, offline walkthrough. Run from this repository. The compiler and its dependencies are bundled.

```bash
node explainer-html/scripts/render.mjs render explainer-html/examples/order-review.md --voice off --json
```

Open the `html` path in the JSON output. Files are temporary by default. Add `--save /absolute/path/page.html` for a permanent copy. Try the [English architecture](explainer-html/examples/architecture.md) or [Thai cache walkthrough](explainer-html/examples/thai-video.md) next.

Automatic narration uses available macOS voices or captions. Select `--voice elevenlabs` or `--voice local` explicitly to send narration to a configured service. Keep credentials outside the document. MP4 export needs Chrome or Chromium and ffmpeg. Rerender older HTML from source before exporting.

[Authoring syntax](explainer-html/references/syntax.md) · [Voices and captions](explainer-html/references/video.md) · [Export and resume](explainer-html/references/export.md) · [Host checks](explainer-html/references/hosts.md)

## Handoff Pack Examples

| Situation | Prompt | What to look for |
| --- | --- | --- |
| Dirty working tree | เตรียม handoff ของ branch นี้ให้เพื่อนทำต่อ | Separate staged, unstaged and untracked work so the recipient knows what a checkout will miss. |
| CI fix | Update HANDOFF.md after this CI fix. | Preserve decisions and distinguish local tests from verified CI results. |
| Repository unavailable | สร้าง HANDOFF.md จากโน้ตนี้ ยังเข้า repo ไม่ได้ | Mark Git fields unavailable and label reported context. |
| Read-only audit | Audit the existing handoff without editing it. / ตรวจสอบ handoff แบบอ่านอย่างเดียว | Compare the file with current evidence and report gaps. |

## Supported Hosts

Replace `<skill>` with a catalog name. Keep the entire folder together, including bundled scripts, references and assets.

| Host | User scope | Project scope |
| --- | --- | --- |
| ChatGPT desktop | Skills sidebar or an imported skill package | Desktop project context or imported skill |
| Codex CLI/IDE | `~/.agents/skills/<skill>` | `<repo>/.agents/skills/<skill>` |
| Claude Code | `~/.claude/skills/<skill>` | `<repo>/.claude/skills/<skill>` |
| Gemini CLI | `~/.agents/skills/<skill>` or `~/.gemini/skills/<skill>` | `<repo>/.agents/skills/<skill>` or `<repo>/.gemini/skills/<skill>` |
| Antigravity 2.0 | `~/.gemini/config/skills/<skill>` | `<repo>/.agents/skills/<skill>` |
| Antigravity CLI (agy) | `~/.gemini/config/skills/<skill>` (shared), or `~/.gemini/antigravity-cli/skills/<skill>` (CLI only) | `<repo>/.agents/skills/<skill>` or the CLI workspace skills location |

For ChatGPT desktop, import the folder or packaged skill through the Skills sidebar. For web and mobile use a plugin that includes the skill. For filesystem discovery use the destination directory **above** `<skill>` as `--dest`. [Antigravity App and CLI](https://antigravity.google/docs/skills/) can share the same user directory.

## Update an Existing Installation

Preview a specific commit first. A differing copy, extra file or symlink at the target reports a conflict (exit 2). Compare local edits and back up the previous folder outside all discovery paths. Install to the vacant destination, confirm a second preview reports `unchanged` and try a sample prompt. To roll back, move the new copy aside and restore the backup to its original path.

## Recommended Skills

The projects below maintain their own skills. Use the linked setup guides to install them separately.

### Frontend Development

#### [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance)

Before you write a custom event handler or add a UI library, it's worth asking what the browser can already do. Modern Web Guidance gives your coding agent practical examples in HTML, CSS, and JavaScript, along with browser support notes and fallbacks.

Say you want a modal to close when someone clicks outside it. The [dialog guide](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/ui-behaviors/light-dismiss-a-dialog.md) shows how to do that with `closedby="any"` on a native `<dialog>` and when you still need a click handler.

[Follow the Chrome team's setup guide](https://developer.chrome.com/docs/modern-web-guidance), then try either prompt in Codex.

- Use `$modern-web-guidance` to check whether we can replace this dialog's click handler with native HTML in the browsers we support.
- ใช้ `$modern-web-guidance` ช่วยปรับ dialog นี้ให้ปิดได้ทั้งตอนกดปุ่มปิดและตอนคลิกด้านนอก ถ้าเบราว์เซอร์ทำได้อยู่แล้วก็ไม่ต้องเขียนโค้ดดักคลิกเพิ่ม

## Contributing

See the [repository layout, validation commands and authoring guide](CONTRIBUTING.md). Try the [Thai and English behavior checks](docs/skill-behavior.md) when changing how a skill responds. See [LICENSE](LICENSE) and the [third-party notices](explainer-html/THIRD_PARTY_NOTICES.md) for bundled code.
