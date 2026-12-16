# Evidence Rules

| Class | Meaning | Treatment |
| --- | --- | --- |
| Verified | Observed from Git, repository files, commands run directly, or an authoritative connected source | State as current fact and identify the source |
| User-provided | Explicitly stated by the user but not independently checked | Keep under User-Reported Context or label the source |
| Unknown or inferred | Not confirmed by available evidence | Mark unknown or assumption; never convert silently to fact |
| Stale | Previously true but older than current repository or authoritative state | Replace machine-derived state and preserve the contradiction when material |
| Conflicting | Two available sources disagree | Report both, prefer direct current repository state for repository facts, and request input only when blocking |

## Tests

- Record a directly observed command with exit code 0 as `Passed` only for what it actually checks.
- Record a directly observed command with non-zero exit as `Failed` or `Blocked`; never omit it.
- Treat a user or CI result as user-provided unless an authoritative connected result was read directly.
- Keep the current branch and HEAD commit in section 1, once each. For a detached checkout use `Detached HEAD` for the branch and the actual commit for HEAD. For missing Git evidence use `Not available`.
- Include a command, working directory, status and concrete result on every row of section 10. Explain the reason for `Not run` or `Blocked`. Both warn in normal mode and fail `--strict`. A documented test failure is valid evidence and still needs attention.

### Example for a handoff after a local review

Suppose a local replay passed, the integration database was unavailable and a teammate reported a green CI run. An illustrative excerpt for section 10 follows. Replace each row with the observed command and result.

| Command | Working Directory | Status | Result |
| --- | --- | --- | --- |
| `python3 -m unittest test_orders` | `services/orders` | Passed | The first read returned 90 in both write orders. The control order stayed at 25. |
| `python3 -m unittest test_order_locks` | `services/orders` | Not run | The integration database was unavailable. Lock timing remains unverified. |

Put the teammate's CI report in section 13 until you verify the run and commit. If the patch exists only in a temporary copy, say where the recipient can recover it or how to repeat the trial. A passing local replay alone cannot tell them which revision is deployed.

## Repository Precedence

Prefer current directly observed repository state over stale `HANDOFF.md` or conversation claims. Report contradictions instead of silently erasing context. Never treat working-tree presence as proof of commit or push state. Mark local-only changes as unavailable to a recipient who only checks out a remote branch. Treat remote-tracking refs as local evidence that may be stale; do not claim current remote state without a separately authorized read.
