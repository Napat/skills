---
schema: 1
title: "ทำไมยอด 90 บาทกลับเหลือ 80 บาท"
subtitle: "ออเดอร์ 7 มี 2 ชิ้น ปรับราคาจาก 40 เป็น 45 บาทต่อชิ้น"
lang: th
theme: shadcn
video: on
voice: off
---
## ก่อนแก้ · งานเก่าเขียนยอดทับ

งานคำนวณอ่านราคาก่อนเริ่ม transaction ที่เขียนยอด ขั้น 2 กับ 3 บันทึกแยกกัน

```sequence
participants:
  worker: {label: "refresh_total", kind: service}
  orders: {label: "orders · 7", kind: database}
  editor: {label: "change_price", kind: service}
messages:
  - {id: read, from: worker, to: orders, label: "1 · อ่านราคา 40"}
  - {id: price, from: editor, to: orders, label: "2 · ราคา 45 ยอด 90"}
  - {id: total, from: worker, to: orders, label: "3 · เขียน 2 × 40 = 80"}
```

```beats
- narration: "งานคำนวณจำราคาชิ้นละ 40 บาทไว้"
  reveal: [read]
  state: {worker: active}
- narration: "ระหว่างนั้นอีกงานปรับราคาเป็น 45 บาท และบันทึกยอด 90 บาท"
  reveal: [price]
  state: {editor: done}
- narration: "ขั้น 3 งานเก่าใช้ราคาเดิมเขียนยอด 80 บาททับ ทำให้ยอดขาด 10 บาท"
  reveal: [total]
  state: {worker: error, orders: error}
```

## หลังทดลองแก้ · คำนวณตอนเขียน

**ขั้น 1** งานคำนวณรับเลขออเดอร์ 7 ไว้ก่อน จากนั้นให้ฐานข้อมูลคูณจำนวนกับราคาปัจจุบันใน UPDATE เดียวที่ขั้น 3

```sequence
participants:
  worker: {label: "refresh_total", kind: service}
  orders: {label: "orders · 7", kind: database}
  editor: {label: "change_price", kind: service}
messages:
  - {id: price, from: editor, to: orders, label: "2 · ราคา 45 ยอด 90"}
  - {id: total, from: worker, to: orders, label: "3 · เขียน 2 × 45 = 90"}
```

```beats
- narration: "รอบนี้งานคำนวณเริ่มด้วยเลขออเดอร์ 7 ยังไม่อ่านราคา"
  state: {worker: active}
- narration: "งานปรับราคาบันทึก 45 บาทต่อชิ้นเหมือนรอบแรก"
  reveal: [price]
  state: {editor: done}
- narration: "ขั้น 3 ยอดใช้ราคาล่าสุด อ่านกลับได้ 90 บาทตั้งแต่ครั้งแรก"
  reveal: [total]
  state: {worker: done, orders: done}
```

## ตรวจรับ · อ่านผลก่อนรันซ้ำ

| ลำดับที่ทดสอบ | ก่อนแก้ | หลังทดลองแก้ |
| --- | --- | --- |
| งานเก่าเขียนทีหลัง | [✗] 80 บาท | [✓] 90 บาท |
| ปรับราคาทีหลัง | 90 บาท | 90 บาท |
| คำนวณอีกครั้ง | 90 บาท | 90 บาท |

ตัวอย่างสมมติใช้ SQLite สอง connection ออเดอร์ 8 คงยอดเดิม 25 บาท ยังไม่ได้ทดสอบการรอล็อกบนระบบจริง

```beats
- narration: "ถ้าตรวจเฉพาะหลังรันซ้ำ ทั้งสองรุ่นจะได้ 90 บาท จึงต้องตรวจยอดตั้งแต่ครั้งแรกที่ทั้งสองงานจบ"
```
