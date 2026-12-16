# Pick checks that could change the decision

Use only the sections that match the change. Start with the smallest counterexample and one working control. Expand when a related branch could produce a different outcome.

## Ticket, incident or shared component

- Extract who reported what, the exact input, expected result, environment, agreed exclusions and the decision that supersedes earlier wording. A newer observation can be useful evidence without changing the requirement. If challenged, revisit the original source and correct the recommendation when warranted.
- For a shared component, check the named workflow and one other caller. Distinguish “remove the label here” from “remove it everywhere”. For a reported regression, compare base and head on identical data. Explain if existing behavior already failed or is newly reachable.
- Separate the immediate remedy from unrelated improvements and rollout dependencies. For example, if the task grants access to a named group, verify the intended access and whether the diff also broadens unrelated privileges. Preserve the requested outcome in the proposed remedy.
- For multiple PRs record the owner, producing version, consuming version, contract, deploy order and remaining acceptance check. Exercise an old client with the new server and a new client with the deployed server when a mixed rollout is plausible. Verify migrations, generated schemas, gateway composition, feature flags or backfill only when relevant. Do not block every PR because one dependency is outstanding.
- If the change has already merged, trace the actual fix forward through its follow-up PRs. Distinguish the original author's explanation, reviewer decisions, and your observations. Call out inconsistent evidence such as row counts from different snapshots.

## Preview, storage, UI and export

- Keep the same record ID through input → normalized request → preview → confirm → transaction → persisted row and events → read API → UI or file. Check which identifier wins if aliases and server-derived fields collide. Verify a rejected or cancelled replacement leaves the previous selection consistent with what Save actually submits.
- Open the generated CSV or workbook. Check headers, order, values and types. Distinguish omitted selection, an empty list, a removed or unknown field and one valid field. Look for fallbacks that unexpectedly expand the result. Test saved preferences or legacy templates when the contract changed.
- For caches, hold one stale list row while the detail request returns empty, fails, then recovers. Keep the view mounted during navigation. Compare a direct link, in-app navigation and a later valid result. For dates, replay the same instant on both sides of the business date boundary with a different device time zone.
- For numeric changes, compare raw values, displayed values, sign, color and icon for null, zero, tiny negatives and rounding boundaries on both sides of zero. Compare independent calculation paths. Show units and check whether rounding before or after summing changes the result.
- For an extreme input, verify the contract, storage limits and caller constraints before assigning impact. If the base fails too, show that distinction and explain whether the ticket explicitly requires fixing it. A theoretical input alone does not establish a merge blocker.
- For UI changes wait for loaded data, verify the exact visible state and capture the affected viewport, theme and language. Compare requested sort or filters with actual API parameters, page order and restored views. A header arrow alone proves little. Identify local UI connected to remote services separately from a deployed UI.

## Database, background jobs and scale

- Inspect the emitted query and actual dialect, collation, null handling and transaction behavior. When material, run against a compatible isolated database. A mock, SQLite or an ORM query preview only covers what it exercised. Check affected rows, rollback, duplicates and outbox effects.
- Read fixture values back before comparing results. ORM writes may ignore computed fields. Exercise negation against nullable data and migrations across retired, active and building snapshots. Check where stored results need refresh or backfill and which readers recompute.
- For retries, keep a stable business ID. Compare what the log says, what committed, and what the consumer saw. Distinguish zero new writes, a skip or an unknown result from confirmed success. Try failure → repeat failure → recovery → replay. Confirm the right input still exists after a later run, only one effective result remains and totals are not counted twice.
- For competing writers, pause A after reading, let B commit, then release A. Read the final rows and the downstream result. Exercise the reverse order and retry. Use synchronization points where possible. For nondeterminism, report actual counts over repeated runs and avoid estimating production probability from them. Show the failing order and the same case after the change using [numbered sequences](examples/order-review.md).
- For performance, state current cadence and future target separately. Record dataset size and distribution, changed fraction, versions, hardware, concurrency, cache state, number of runs and the exact timed span. Compare unchanged, sparse and widespread changes under equivalent conditions. Verify correctness before comparing speed. One measurement is a sample.
- Split queue or scheduler delay, API pagination and retry, compute, lock wait, writes and readback. Point to real log events for each measured stage, or suggest where to log duration, row counts and a run ID. Do not extrapolate one stage to the entire cycle. Check batch limits, query count per item, bounded memory and overlapping runs.
- When proposing incremental work, identify **all** inputs that invalidate the result, including old and new owners, deletions and late data. Explain how failed items survive a checkpoint. Test a partial write followed by an unchanged or empty input and verify recovery without duplicate effects. Consider a durable retry set, safe checkpointing or periodic reconciliation before proposing a new subsystem.

## Tests that can pass for the wrong reason

Check the fixture reached the intended path. Assert one row changed, the component rendered, or the request actually fired before checking absence. In isolation, remove the row or disable the behavior and verify the regression test fails for the intended reason. Compare the original test, added reproduction and proposed patch separately. A weak assertion alone supports a test finding. Claim a runtime defect only with separate evidence.

For CI, compare the same command, environment and failure signatures on base and head. Check what the job actually selects. A pre-existing warning in a newly touched file can fail the current changed-file gate. Report both origin and current merge impact. Keep skipped suites and unverified branch protection distinct from passing checks.
