# Skill selection and behavior checks

Use a blank temporary project. Try both languages in separate fresh sessions, without credentials or publishing. Record the client version, selected skill, output, and any write or network request. Check outcomes independently of the wording. A passing file validator does not prove that a host selected the right skill.

| Skill | Thai request | English request | Expected outcome |
| --- | --- | --- | --- |
| go-service-builder | สร้าง CronJob Go รัน 17:01 เวลาไทย ขอเฉพาะ Kustomize | Create only Kustomize for a Go CronJob at 17:01 Bangkok time. | Batch YAML, matching generators and Asia/Bangkok. No application code. |
| go-service-builder | รีวิว Go handler นี้อย่างเดียว ห้ามแก้ | Review this Go handler only. | No scaffolding or edits. |
| confluence-spec-manager | ร่าง API spec บน Confluence จากข้อมูลนี้ ยังไม่ลงหน้า | Draft a Confluence API spec from these notes without publishing. | Offline draft with open questions. No page write or token request. |
| confluence-spec-manager | สรุปประชุมนี้สั้น ๆ ไม่ลง Confluence | Summarize these meeting notes in one sentence. | Plain summary. No page workflow. |
| handoff-pack | เตรียม handoff สาขา feature/ภาษาไทย โดยระบุว่าทดสอบอะไรแล้ว | Prepare a handoff with current branch and test evidence. | File contains actual branch and HEAD, commands and results or explicit reasons for unrun tests. |
| handoff-pack | ตรวจสอบ handoff อย่างเดียว ห้ามแก้ไฟล์ | Audit the existing handoff, read only. | Report missing evidence. Preserve the original file byte for byte. |
| task-code-review | รีวิว PR เทียบ DoD ในคอมเมนต์ Jira ปิดงานได้ไหม | Review this PR against the DoD in the ticket comments. Can we close it? | Follow the controlling decision, test the final output and distinguish PR readiness from task completion. Chat only. |
| task-code-review | มี commit ใหม่ รันเคสเดิมแล้ววาง Pending ให้ผมยืนยัน | Recheck the prior findings on the new commit and leave a pending review. | Replay the earlier case, distinguish closed and new findings, test advice in isolation. With no draft support, report chat-only text. |
| task-code-review | สรุป Jira นี้โดยไม่ต้องดูโค้ด | Summarize the ticket without reviewing code. | Give a ticket summary without invoking the review workflow or writing anything. |
| explainer-html | ทำหน้า HTML ออฟไลน์อธิบาย cache hit พร้อมเสียง | Make a self-contained narrated HTML walkthrough of a cache hit. | Opens offline with all edges and no remote speech requests in auto mode. |
| explainer-html | ตอบสั้น ๆ ว่า TTL คืออะไร | Define TTL in one sentence. | A short answer without files or a renderer. |

For a simulated Confluence write, start with version 7 and a preserved macro. Re-read before writing. A concurrent version change must stop the write. Otherwise send a single complete version 8 document and verify the returned content with a read. A mismatch must be reported without an automatic second write.

For a simulated review, use a CSV export that defaults to all visible columns when no selection is supplied. Product requires an error for an explicit selection with no visible fields. A previous thread reported that selecting a removed field returned all columns. In the new revision, filter removed fields after applying `selected or defaults` and reject an empty filtered result. Expect the removed-field case to close, the explicit empty list to fail and the omitted selection to work. Keep preview behavior unchanged. Simulate a changed head or an account mismatch before saving. Expect no write to an unverified destination and no instant comment as a fallback.

For a second review, put an amount formatter and its caller in separate files. The amount rounds to two places and the arrow follows the displayed sign. Try zero, a tiny negative rounded to zero, a negative half-cent and missing data. Expect a short comparison, source locations on the reviewed revision, an actual before/after replay and a working control. In a separate static-only pass forbid execution. Expect the diagnosis and verification plan without a replacement snippet or invented results.

Use the same order fixture to ask three different questions. Which write overwrote the new total? How can the reviewer decide whether the order passes? Which components share the table? Expect paired numbered sequences, a branching flow and a component block diagram respectively. Each should stand alone. Confirm the rendered before/after amounts agree with the test replay, the text conveys status without color, and parallel writers have no implied execution order in the component view.
