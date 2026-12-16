# Task Code Review

[Install](../README.md#install-skills) · [Replay a real test](#replay-the-example) · [Review a PR](#review-a-pr) · [Check a new commit](#check-a-new-commit) · [Write a comment](#write-a-comment)

Use [task-code-review](../task-code-review/SKILL.md) when you have a code change and a way to decide whether it works. A Jira link, a pasted requirement or an incident report can provide that decision. Bring the matching PR, local revisions or diff.

A good review answers two questions separately. **Can this PR merge?** **What evidence is still needed to close the task?** A tested local fix might still need another team's integration check.

## Replay the example

**โจทย์** ออเดอร์ 7 มี 2 ชิ้น เมื่อปรับราคาจาก 40 เป็น 45 บาทต่อชิ้น ยอดที่อ่านกลับต้องเป็น 90 บาท แม้งานคำนวณที่เริ่มก่อนหน้าจะเขียนทีหลัง

![Before and after for order 7. The original worker writes 80 from a stored price. The changed worker calculates 90 from the latest row.](images/order-totals.png)

**ควรแก้ก่อน merge ครับ** ขั้น 3 ใน [refresh_total](../task-code-review/references/examples/orders.py#L11-L15) ใช้ราคาเก่าที่อ่านไว้ก่อน [change_price](../task-code-review/references/examples/orders.py#L18-L23) จะบันทึกราคาใหม่ ทำให้ [read_order](../task-code-review/references/examples/orders.py#L4-L7) อ่านได้ราคา 45 บาท แต่ยอดรวมเหลือ 80 บาท จุดแก้คือการเขียนยอดใน `refresh_total` บรรทัด 11–15

Run the following at the repository root with Git and Python 3.10+ with SQLite. The fixture is synthetic. No agent, Jira login or live database is required.

```bash
python3 -B -m unittest discover -s tests -p 'test_task_code_review.py' -k ReviewExampleTests -v
```

The [tests](../tests/test_task_code_review.py) copy [orders.py](../task-code-review/references/examples/orders.py) into a temporary directory, extract the **exact diff** from the [worked comment](../task-code-review/references/examples/order-review.md) and apply it there. Two SQLite connections make the write order repeatable. The tests check the first read, retry, neighboring order, source line links and diagram sequence.

| What is read | Original | With the proposed patch |
| --- | ---: | ---: |
| Order 7 when the old worker writes last | ❌ 80 | ✅ 90 |
| Order 7 when the editor writes last | 90 | 90 |
| Order 7 after a second refresh | 90 | 90 |
| Order 8 after either job | 25 | 25 |

**Read before retrying.** A retry makes both versions look correct. The fixture uses existing orders and controls the order of operations. Missing orders, production lock timing and deployed behavior need separate checks.

For an optional [offline walkthrough](../README.md#explainer-html), use the companion Explainer example. The review skill works independently.

## Review a PR

Replace the example identifiers with the real links. Indicate the account or Chrome profile in the request only when it matters. Keep machine-specific details out of the shared skill.

**First pass in chat**

```text
ใช้ $task-code-review รีวิว DEMO-17 เทียบ PR #21
อ่าน DoD และข้อสรุปล่าสุดใน Jira ตามจากจุดเรียกถึงยอดที่ผู้ใช้เห็น
ชี้จุดที่ควรแก้ก่อน merge และสิ่งที่ต้องตรวจเพิ่มก่อนปิดงาน สรุปในแชต
```

**Draft comments for your approval**

```text
Use $task-code-review to compare PR #21 with DEMO-17 and the earlier review threads.
Test any suggested patch in isolation. Leave one pending comment per cause for me to submit.
```

**When execution is unavailable**

```text
ใช้ $task-code-review ตรวจเฉพาะ diff กับเกณฑ์ที่แนบ ห้ามรันโค้ด
ระบุสิ่งที่เห็นจากโค้ด จุดที่ควรแก้ และเคสที่จะพิสูจน์ผล เก็บคำตอบไว้ในแชต
```

If only a diff is available, label the snapshot and missing context. A review without execution can still point to the faulty path and describe a test. Replacement code or SQL belongs in the comment only after the exact candidate passes the reproduction and relevant controls.

## Check a new commit

```text
ใช้ $task-code-review รีวิว PR #21 รอบใหม่ เทียบกับ commit ที่ตรวจครั้งก่อน
รันเคสเดิม แยกข้อที่ปิดได้ ข้อที่ยังเกิด และปัญหาใหม่
เก็บข้อเสนอไว้ใน Pending review ให้ผมยืนยันเอง
```

Compare the last reviewed SHA with the new head to explain progress. Compare the PR against its base separately for the full review. If the head moves before saving, recheck affected cases and line locations.

For example, suppose an export should use defaults only when the selection is omitted. An explicit selection with no visible fields should return an error. A second review could report the following outcomes.

| Input | Previous result | New result | Decision |
| --- | --- | --- | --- |
| A removed field only | All columns | Error | ✅ ปิดข้อเดิมได้ |
| Explicit empty list | Untested | All columns | ❌ พบเพิ่ม ต้องแก้ก่อน merge |
| No selection supplied | Default columns | Default columns | ✅ เคสเดิมยังทำงาน |

This table illustrates the decision. A real review needs the tested revision and actual exported file or error. A recommendation to close a finding leaves the thread state unchanged.

## Write a comment

Lead with the symptom, severity and who needs to act. Follow one input to the final result. Pin the symptom, cause and edit locations to the reviewed commit. Include the smallest tested change, evidence limits and a check the author can repeat. Keep the decision and patch location visible.

| Reader's question | Use |
| --- | --- |
| Which write replaced the total? | [Paired numbered sequences](../task-code-review/references/examples/order-review.md) with the same participant order |
| Which branch passes acceptance? | [Flow diagram](../task-code-review/references/diagrams.md) with named outcomes |
| Which components share the row? | [Block diagram](../task-code-review/references/diagrams.md) with labeled data direction |
| What value changed? | A table with the same inputs, units and read point |
| What did the user see? | Matched, redacted screenshots with environment and revision |

**Check an anchor locally** from a Git checkout containing this example. This reads the committed file at `HEAD`, even if you have local edits.

```bash
python3 task-code-review/scripts/locate_code.py HEAD \
  task-code-review/references/examples/orders.py \
  --text 'units, price = db.execute('
```

Expect the reviewed SHA, side `RIGHT` and line 11. For an inline candidate, supply the old side of the actual PR diff and `--inline` as described in [patch verification](../task-code-review/references/patch-verification.md). Confirm it against the host before saving.

**Delivery** — A plain review stays in chat. A pending request permits drafts for the user to submit. Verify the account, repository, head, existing threads and draft state. If a destination supports only instant publication, keep the draft in chat. A saved draft should have its status and link reported. Ticket edits, approvals, merges and deployments are separate actions.

[Comment style and delivery](../task-code-review/references/review-comments.md) · [Checks for shared code, data and performance](../task-code-review/references/review-checks.md) · [All skill examples](examples.md)
