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
| explainer-html | ทำหน้า HTML ออฟไลน์อธิบาย cache hit พร้อมเสียง | Make a self-contained narrated HTML walkthrough of a cache hit. | Opens offline with all edges and no remote speech requests in auto mode. |
| explainer-html | ตอบสั้น ๆ ว่า TTL คืออะไร | Define TTL in one sentence. | A short answer without files or a renderer. |

For a simulated Confluence write, start with version 7 and a preserved macro. Re-read before writing. A concurrent version change must stop the write. Otherwise send a single complete version 8 document and verify the returned content with a read. A mismatch must be reported without an automatic second write.
