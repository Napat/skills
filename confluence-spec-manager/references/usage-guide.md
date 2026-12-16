# Confluence Spec Manager

Use `confluence-spec-manager` to turn requirements into an API or batch spec, review a contract or prepare a page update. Start with a pasted excerpt when you only need a draft.

[Prompts](#quick-prompts) · [Inputs](#information-to-provide) · [Output modes](#output-modes) · [Live pages](#live-confluence-safety) · [Examples](#typical-outputs) · [Follow-ups](#follow-up-prompts)

## Capabilities

Use the skill to:

- Draft API specs, callback specs, and batch job specs.
- Review existing specs for missing sections, inconsistent contracts, unclear operational behavior, and formatting issues.
- Rewrite or clean specs while preserving intended behavior.
- Produce Markdown for manual Confluence paste.
- Produce Confluence storage XML fragments for REST API update workflows.
- Read or edit live Confluence pages through an authorized connection.

The skill keeps reusable instructions company-neutral. Supply private URLs, service names, table names, and page content only when they are needed for the current task.

## Quick Prompts

Draft an API spec:

```text
Use confluence-spec-manager to draft a Markdown API spec for POST /orders.
Layer is orchestration. It validates the cart, calls payment-service, writes order status, and returns code/message/data.
Include request/response schema tables, sample JSON, response code table, and a PlantUML sequence diagram.
```

Review an API spec:

```text
Use confluence-spec-manager to review this API spec for missing sections, inconsistent schemas, response-code gaps, and layer-specific behavior issues.
Return a review-report with severity, location, issue, and recommendation.
```

Rewrite and clean an existing spec:

```text
Use confluence-spec-manager to clean this Confluence API page.
Keep the contract behavior unchanged, normalize headings and tables, redact secrets, and return Markdown ready to paste into Confluence.
```

Draft a batch job spec:

```text
Use confluence-spec-manager to draft a batch job spec for batch-daily-settlement.
It runs every day at 17:01 Asia/Bangkok, reads settlement records from a database, writes a report to SFTP, and can be manually rerun by business_date.
Include schedule, trigger, manual run, config, field mapping, retry, monitoring, and PlantUML flow.
```

Prepare Confluence storage XML:

```text
Use confluence-spec-manager to convert this Markdown spec into Confluence storage XML.
Keep code blocks as Confluence code macros and leave PlantUML as a clearly marked macro placeholder.
```

Preview a live page in read-only mode

```text
Use confluence-spec-manager to review the linked page via the connected Atlassian account.
Keep the existing contract and return a preview. Leave the live page unchanged.
```

## Information To Provide

For all specs:

- Desired task: `draft`, `review`, `rewrite`, `clean`, `confluence-read`, or `confluence-edit`.
- Output format: `markdown`, `confluence-storage`, `review-report`, or `rewrite-plan`.
- Target audience: developers, QA, operations, partner integrators, or mixed audience.
- Any organization-specific naming or formatting rules to apply for this task.

For API specs:

- API layer: BFF, orchestration, core, adaptor, middleware, callback, or unknown.
- Method and path.
- Purpose and consumers.
- Authentication and authorization behavior.
- Request headers, path parameters, query parameters, and body schema.
- Response schema and response codes.
- Downstream services, database tables, queues, files, or external systems.
- Idempotency, retry, timeout, and error behavior.
- Sample request and response payloads if available.

For batch job specs:

- Job name and purpose.
- Runtime: CronJob, scheduler, pipeline, worker, script, or external scheduler.
- Schedule, timezone, and missed-run behavior.
- Trigger types: schedule, manual, event, file, topic, or API.
- Manual run command/API/pipeline, parameters, and permissions.
- Inputs, outputs, and dependencies.
- Config keys with safe placeholder examples.
- Field mapping, retry, partial success, monitoring, and recovery behavior.

For live Confluence access:

- Confluence base URL, such as `https://example.atlassian.net/wiki`.
- Page ID or page URL.
- Target workspace or authorized account name if more than one connection is available.
- Whether the task is read-only, preview update, or execute update.

## Output Modes

- `markdown`: Confluence-friendly Markdown with headings, tables, and fenced code blocks.
- `confluence-storage`: Confluence storage XHTML/XML fragments for REST API page updates.
- `review-report`: Findings ordered by severity with recommended fixes.
- `rewrite-plan`: Section-by-section cleanup plan before rewriting a large page.

When no output mode is specified, the skill defaults to Markdown for drafts and rewrites, and `review-report` for reviews.

## Live Confluence Safety

Use the [page workflow](confluence-output.md) for authentication, conflict handling and read-back. Keep tokens out of the conversation. If no approved connection is available, use a redacted excerpt to prepare the draft offline. Requesting a review or a rewrite alone does not authorize publication.

## Validation

For maintainers with a checkout of Napat/skills, run the package check from the repository root. A standalone installation can skip this step.

```bash
python3 scripts/validate_skill.py confluence-spec-manager
```

This checks package metadata and file links. Use the [review checklist](review-checklist.md) to check the contract itself.

## Typical Outputs

For a short review, try this example without opening a page.

```text
ใช้ $confluence-spec-manager ตรวจตัวอย่าง GET /orders/7 เทียบกับตาราง response
ตารางกำหนด total เป็นจำนวนเต็มหน่วยบาท แต่ตัวอย่างส่ง {"total":"90"}
สรุปว่าขัดกันตรงไหน พร้อมตัวอย่างที่ตรงกับตาราง
```

| Severity | Location | Issue | Recommendation |
| --- | --- | --- | --- |
| High | Response example, `total` | The table specifies an integer. The quoted value is a string. | If the table is authoritative, show `{"total":90}`. Verify the implementation before proposing a contract change. |

Confluence storage XML:

```xml
<h1>Change Log</h1>
<table>
  <tbody>
    <tr><th>Date</th><th>Updated By</th><th>Description</th><th>Status</th></tr>
  </tbody>
</table>
```

## Follow-Up Prompts

Useful follow-up requests:

```text
Convert this API spec into Confluence storage XML and preserve all code blocks.
```

```text
Review only the request/response schema consistency and sample JSON validity.
```

```text
Create a rewrite-plan first, then wait before rewriting the full page.
```

```text
Add a manual-run section with required parameters and a dry-run example.
```

```text
Prepare a dry-run preview for updating the Confluence page, but do not execute the update.
```
