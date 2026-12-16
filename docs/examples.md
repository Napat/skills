# Five tasks from one order

[Install a skill](../README.md#install-skills) · [Review a change](#task-code-review) · [Draft a spec](#confluence-spec-manager) · [Schedule a job](#go-service-builder) · [Explain the result](#explainer-html) · [Hand off](#handoff-pack)

Order 7 contains two items. A price change from 40 to 45 baht should leave the total at 90, even if a background job finishes late. Use any example independently. Each pair of prompts asks for the same work in Thai and English. The service and deployment names are illustrative.

## task-code-review

Run from a checkout of this repository. The [sample Python file](../task-code-review/references/examples/orders.py) and [replay tests](../tests/test_task_code_review.py) stand in for a PR and a ticket.

```text
ใช้ $task-code-review ตรวจ task-code-review/references/examples/orders.py
ออเดอร์ 7 มี 2 ชิ้น ถ้าปรับราคาจาก 40 เป็น 45 บาท ยอดต้องเป็น 90 ทั้งสองลำดับการเขียน
ลองเคสใน tests/test_task_code_review.py แล้วสรุปในแชตว่าควรแก้ตรงไหนก่อน merge
```

```text
Use $task-code-review on task-code-review/references/examples/orders.py.
Order 7 has two items. Changing the price from 40 to 45 must leave a total of 90 in either write order.
Run the cases in tests/test_task_code_review.py and report any merge blocker in chat.
```

**Expected finding** — The old worker can write 80 after the editor saves 90. Show the first read, the exact write to change and the tested result. [Replay the patch](task-code-review.md#replay-the-example).

## confluence-spec-manager

```text
ใช้ $confluence-spec-manager ตรวจสเปก GET /orders/7 จากข้อความนี้
ตาราง response ระบุว่า total เป็นจำนวนเต็มหน่วยบาท แต่ตัวอย่างคือ {"total":"90"}
ขอข้อสังเกตและตัวอย่างที่ตรงกับตารางในแชต ยังไม่แก้หน้า Confluence
```

```text
Use $confluence-spec-manager to review this excerpt for GET /orders/7.
The response table defines total as integer baht. The example is {"total":"90"}.
Show the mismatch and a table-compatible example in chat. Leave the page unchanged.
```

**Expected finding** — The quotes make the value a string. The table calls for `{"total":90}`. Verify the live response separately if the contract is in doubt. [More spec examples](../confluence-spec-manager/references/usage-guide.md).

## go-service-builder

Use an empty scratch directory. The example image name is a placeholder.

```text
ใช้ $go-service-builder สร้างเฉพาะ Kustomize สำหรับ CronJob ชื่อ order-totals
ใช้ image ตัวอย่าง registry.example.com/order-totals:1.2.0 รันทุกวัน 17:01 เวลา Asia/Bangkok
ขอ base กับ overlay uat เท่านั้น ตรวจด้วย kustomize build โดยไม่ deploy
```

```text
Use $go-service-builder for Kustomize only. Schedule order-totals daily at 17:01 Asia/Bangkok
with example image registry.example.com/order-totals:1.2.0. Create a base and only the uat overlay.
Run kustomize build and leave the cluster unchanged.
```

**Expected output** — The rendered CronJob should contain this excerpt. The request needs no Go module or long-running Service.

```yaml
kind: CronJob
spec:
  schedule: "1 17 * * *"
  timeZone: "Asia/Bangkok"
```

Check the [complete batch pattern](../go-service-builder/references/kustomize-patterns.md#cronjob) before adapting the example. A successful render only confirms the generated manifests.

## explainer-html

```text
ใช้ $explainer-html ทำ HTML ภาษาไทยแบบออฟไลน์ มีคำบรรยาย ไม่ใช้เสียง
อธิบายว่าทำไมงานที่จำราคา 40 บาทถึงเขียนยอด 80 ทับ 90 เมื่อของ 2 ชิ้นขึ้นราคาเป็น 45 บาท
เทียบกับการใช้ราคาปัจจุบันตอนเขียน แล้วแสดงผลก่อนลองซ้ำ
```

```text
Use $explainer-html to make an offline Thai walkthrough with captions and no audio.
Show how a worker using a stale price of 40 overwrites 90 with 80 after two items rise to 45 each.
Compare using the current price at write time and show the result before a retry.
```

**Expected output** — A standalone page with two sequences and a results table. [Render the sample](../README.md#explainer-html) or inspect the [three chapters and captions](../explainer-html/examples/order-review.md).

## handoff-pack

Use a disposable project for creation. If it already contains `HANDOFF.md`, ask for an update or a read-only audit.

```text
ใช้ $handoff-pack เตรียม HANDOFF.md ให้คนที่รับช่วงตรวจยอดออเดอร์
แยกผลทดสอบในเครื่องออกจาก CI และ UAT ระบุไฟล์ที่ยังไม่ commit กับวิธีรันเคสซ้ำ
เก็บไว้ในเครื่อง ไม่ต้อง commit หรือ push
```

```text
Use $handoff-pack to prepare HANDOFF.md for the developer checking order totals.
Separate local results from CI and UAT. List uncommitted files and how to replay the case.
Keep the handoff local without committing or pushing.
```

**Expected output** — A [structured handoff](../handoff-pack/references/handoff-template.md) with the actual Git state, observed commands and outcomes, plus any missing evidence. The next developer should know whether checking out the branch is enough to reproduce the result.

| If you need… | Ask for… | Check the outcome |
| --- | --- | --- |
| An audit | `ตรวจ HANDOFF.md แบบอ่านอย่างเดียว` | Report stale evidence and keep the file unchanged. |
| An update after CI | `Refresh HANDOFF.md after this CI run.` | Preserve decisions and identify the run and revision, or label the result unverified. |
| A handoff from notes | `สร้าง HANDOFF.md จากโน้ตนี้ ยังเข้า repo ไม่ได้` | Mark Git fields unavailable, separate reported facts and give verification steps. |
