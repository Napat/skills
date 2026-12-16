---
name: task-code-review
description: Review or re-review code changes, pull requests or merge requests against a Jira ticket, issue, incident, or supplied acceptance criteria. Trace actual behavior, reproduce findings, test proposed fixes, and assess merge readiness per PR and completion per task. Use for รีวิว PR เทียบ Jira, ตรวจ DoD กับโค้ด, มี change มาแล้วเช็กข้อเดิม, or วาง pending review. Skip ticket-only summaries, implementation requests, and unrelated code explanations.
---

# Task Code Review

Help the reviewer decide what must change, which past findings can close and what evidence the task still needs. Use the user's language and a natural teammate voice. In Thai, be polite and concrete. Answer the decision first, then show the evidence that changes it.

## Establish the target and delivery

- Resolve the requested ticket, product, repository, PR and base branch from the conversation, links and available sources. A pasted spec, diff or local branch can suffice. Follow linked PRs that implement this task. Keep separate tickets separate, even when they touch shared code. Ask only about ambiguity that affects the review.
- Honor the user's account, browser profile and tool choices for this task. Keep machine settings outside this skill. If a Chrome profile is specified, verify the selected profile and signed-in service identity before accessing private material. Never silently switch accounts or use an excluded integration. Otherwise use available authorized access. If identity or access is uncertain, continue with safe local or supplied evidence and identify the gap.
- A review or merge-readiness question alone produces a chat report. “วางคอมเมนต์ใน PR” or “Pending review” requests review drafts for the user to submit. Carry a pending-only instruction through the same review unless changed. Publishing requires explicit permission for the specific comments. A review grants no permission to edit the source branch, change tickets, resolve threads, approve, merge or deploy.

## Derive the expected behavior

1. Read the original request, current acceptance criteria or Definition of Done (DoD), relevant decisions in comments, linked specs and incident evidence. Check what was superseded, deferred and explicitly preserved. Cite the controlling decision. Treat a PR description as a claim to test. Surface material conflicts or missing criteria without inventing requirements.
2. For each PR, confirm the actual remote base and current head SHA, commits, diff, checks, merge conflicts and earlier discussions, including outdated and pending ones when visible. Check the nested repo or submodule actually under review. If limited to a snapshot, name the revision and unknowns. Never infer freshness from a local branch.
3. Map each criterion to an observable result, responsible code path and a discriminating test. Compare against the base to distinguish a regression, an unmet requirement, an existing issue and an optional improvement. For shared code, cite why adjacent behavior must survive and show the changed path that broke it. Include the PR conversation or decision thread with the source link when available. Identify whose claim it is.

## Trace, reproduce and test the advice

- Follow one small input from the caller through validation, transformation, persistence and side effects, then independently through the actual reader to the screen, API or exported file. Name the boundary you verified. Check a neighboring case that should keep working. Select relevant probes from [review checks](references/review-checks.md) for multiple services, state transitions, data writes, test quality, timing or scale.
- Before recommending code or SQL, follow [patch verification](references/patch-verification.md). Reproduce on the untouched head and run the **exact** candidate on the same input in isolation, including a working control and relevant regressions. Preserve local edits. Verify where the bug appears, where it originates and what lines to change at the reviewed SHA. The optional [location checker](scripts/locate_code.py) reads local Git objects.
- Only show replacement code that passed this check. If evidence is incomplete, still explain the finding, verified source location, desired behavior, what blocked testing and the next confirming test. Withhold untested patch snippets, including in diagrams, attachments and pending replies. Keep this limitation local to the affected issue.
- Keep results tied to the revision, command, fixture and environment. Separate direct runs, source inference, CI (including skipped checks), team reports and independently verified deployed behavior. Distinguish a broken harness or unavailable service from a failed product assertion. Never report a prototype as an authored fix or a local pass as UAT.

## Re-review on a new head

Recover the last reviewed SHA **per PR** and the original case and thread for each finding. Compare that SHA to the new head, separately from the full PR diff against its base. If the previous SHA is unavailable, say so and replay what can be recovered. Check new changes and interactions even if every old test passes.

Record each prior finding as **ปิดได้ / ยังเกิด / แก้บางส่วน / ยังยืนยันไม่ได้** with the previous and current outcomes and evidence. A resolved thread, renamed function or green check alone does not close a finding. Keep new issues separate. If the fix lives in another PR, say which version was tested and what integration remains.

## Make the result easy to act on

- Start with the decision per PR and separately what remains to close the ticket. For a merged PR, discuss release, verification or a follow-up correction. For “merge ได้เลยใช่มั้ย” keep the answer short. State what happens if left unchanged.
- Separate **observed product failure**, **CI or test gap**, **post-deploy check** and **another team's work**. A missing test and a broken product have different remedies. Explain what blocks merge and why. Treat unknowns as unknowns.
- For both chat and PRs, choose one visual that answers the reader's question. Compare values in a table and UI states in matched screenshots. For diagrams follow [diagram selection and examples](references/diagrams.md). Use a before/after **sequence** for races and shared writes, a **flowchart** for decision paths or a **block diagram** for ownership and dependencies. A simple finding needs only a sentence.
- Number ordered steps and refer to the decisive step in the text. Align both versions and keep component order stable. Use neutral surfaces with restrained color, readable labels and a symbol or word for each outcome. Verify the rendered result when possible. Keep the conclusion and action readable without opening a diagram or a collapsed block.

## Write and deliver

Use [review comments](references/review-comments.md) for findings and replies. Write one actionable comment per distinct cause. Lead with severity, symptom, impact and disposition. Include the smallest repro, expected and actual values, commit-pinned cause and patch locations, verified remedy when available, evidence limits and executable acceptance steps. Attach useful, sanitized evidence when the delivery mode permits.

Before staging any review, recheck the account, target, latest SHA, existing drafts and threads. If the head moved, re-evaluate affected paths, rerun cases and re-anchor first. If the head cannot be verified or keeps moving, report the last verified SHA and keep affected drafts in chat. Apply the delivery checks in the comments guide. No finding means no filler comment.

Finish with what must change before merge, what can close, remaining follow-ups with owners and release dependencies, then untested boundaries. Avoid repeating the opening. Give the actual delivery status and direct links for each saved comment.
