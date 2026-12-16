# ตัวอย่างรีวิวเมื่อสองงานเขียนยอดเดียวกัน

ตัวอย่างนี้ใช้ [orders.py](orders.py) ในเครื่องและจำนวนเงินเต็มบาท ไม่มี PR ออนไลน์ ในงานจริงให้ใช้ลิงก์ commit และ PR ของงานที่ตรวจ

## [P1] เปลี่ยนราคาแล้ว แต่งานคำนวณรอบเก่าเขียนยอดสั่งซื้อทับ

**ควรแก้ก่อน merge ครับ** ออเดอร์ 7 มี 2 ชิ้น พอปรับราคาจาก 40 เป็น 45 บาท ยอดขึ้นเป็น 90 บาทถูกแล้ว แต่พองานคำนวณที่เริ่มก่อนหน้านั้นจบ ยอดกลับเหลือ 80 บาท ยอดที่อ่านกลับจึงต่ำกว่าที่ควรเป็น 10 บาท แนะนำให้คำนวณจากแถวปัจจุบันตอนเขียนครับ

**จุดที่ตรวจพบ** [read_order บรรทัด 4–7](orders.py#L4-L7) อ่านราคากับยอดจากแถวเดียวกันได้ `(45, 80)` ปัญหาเกิดตอนเขียนข้อมูล งาน [refresh_total บรรทัด 11–15](orders.py#L11-L15) อ่านราคา 40 ไว้ก่อน แล้วนำมาคูณในแอปและเขียนทับหลังจาก [change_price บรรทัด 18–23](orders.py#L18-L23) บันทึกราคาใหม่แล้ว

**ดูขั้นที่ 3** ฝั่งเดิมใช้ราคา 40 จากขั้น 1 ส่วนสำเนาที่แก้ใช้ราคา 45 จากแถวปัจจุบัน ทั้งสองภาพเริ่มด้วยข้อมูลเดิม ขั้น 1 อยู่นอก transaction ที่เขียนยอด ส่วนขั้น 2 และ 3 แต่ละขั้นเริ่มและ commit ใน transaction ของตัวเอง

**ก่อนแก้ · ยอดขาด 10 บาท**

```mermaid
---
config:
  sequence: {mirrorActors: false, messageMargin: 44, actorMargin: 70, messageAlign: left, noteMargin: 12}
  themeVariables:
    actorLineColor: "#92A6BF"
    actorBkg: "#EFF5FF"
    actorTextColor: "#193552"
    actorBorder: "#6484AB"
    noteBkgColor: "#FFF1EE"
    noteBorderColor: "#BA5146"
    noteTextColor: "#922F25"
---
sequenceDiagram
    autonumber
    participant W as refresh_total
    participant D as orders · 7
    participant P as change_price
    W->>D: อ่าน 2 ชิ้น ราคา 40
    P->>D: บันทึกราคา 45 ยอด 90
    W->>D: ใช้ราคาเดิม 2 × 40
    Note over D: ✗ ยอดผิด 80 บาท
```

**หลังทดลองแก้ · ยอดตรงกับราคาล่าสุด**

```mermaid
---
config:
  sequence: {mirrorActors: false, messageMargin: 44, actorMargin: 70, messageAlign: left, noteMargin: 12}
  themeVariables:
    actorLineColor: "#92A6BF"
    actorBkg: "#EFF5FF"
    actorTextColor: "#193552"
    actorBorder: "#6484AB"
    noteBkgColor: "#E7F8F2"
    noteBorderColor: "#27836D"
    noteTextColor: "#095E50"
---
sequenceDiagram
    autonumber
    participant W as refresh_total
    participant D as orders · 7
    participant P as change_price
    W->>W: รับ order_id 7
    P->>D: บันทึกราคา 45 ยอด 90
    W->>D: ใช้ราคาปัจจุบัน 2 × 45
    Note over D: ✓ ยอดถูก 90 บาท
```

**จุดแก้** ใน `orders.py` ให้แทนที่บรรทัด 11–15 ของ `refresh_total(db, order_id)` ด้วยการคำนวณใน `UPDATE` เดียว ใช้ `order_id` เดิมและคงขอบเขต transaction ไว้

```diff
--- a/orders.py
+++ b/orders.py
@@ -10,9 +10,6 @@
 def refresh_total(db, order_id):
-    units, price = db.execute(
-        "SELECT units, unit_price FROM orders WHERE id = ?", (order_id,)
-    ).fetchone()
     with db:
-        db.execute("UPDATE orders SET total = ? WHERE id = ?", (units * price, order_id))
+        db.execute("UPDATE orders SET total = units * unit_price WHERE id = ?", (order_id,))


 def change_price(db, order_id, price):
```

ผมลอง patch นี้กับ SQLite สอง connection ในเครื่อง ลำดับเดิมได้ 80 บาทก่อนแก้และ 90 บาทหลังแก้ เมื่อสลับให้งานคำนวณจบก่อนเปลี่ยนราคา ยอดสุดท้ายยังเป็น 90 บาท ยังไม่ได้ทดสอบการรอล็อกบนฐานข้อมูลจริงครับ

**ตรวจรับ** ให้สองงานสลับกันเขียนก่อนและหลัง แล้วรันงานคำนวณซ้ำ ออเดอร์ 7 ต้องมีราคา 45 ยอด 90 หลังเปลี่ยนราคา และยอดของออเดอร์อื่นต้องเท่าเดิม
