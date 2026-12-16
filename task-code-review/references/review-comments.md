# Review comments and replies

ให้คนที่เพิ่งเปิด PR รู้จากย่อหน้าแรกว่าเกิดอะไรขึ้น กระทบใคร และต้องทำอะไรต่อ ใช้ภาษาพูดที่สุภาพ ตัดศัพท์ที่ไม่จำเป็น ปรับภาษาให้ตรงกับผู้อ่าน

## เลือกวิธีอธิบายตามคำถาม

| คำถามของคนอ่าน | วิธีแสดงผล |
|---|---|
| ต้องแก้อะไรก่อน merge | เปิดด้วยคำตัดสินและเหตุผล ถ้ามีหลายข้อใช้ตารางสั้น ๆ แยกสิ่งที่ต้องแก้ ข้อที่ปิดได้ และเจ้าของงานต่อ |
| ค่าไหนผิด ผิดเท่าไร | ใช้ตาราง **ข้อมูลตั้งต้น / ผลจริงที่ SHA / ที่ควรได้ / หลังลองแก้** ใส่หน่วยและตัวเลขจริง ถ้ายังไม่ได้ลองแก้ให้ตัดคอลัมน์นั้นออก |
| ใครเขียนทับใคร เงื่อนไขไหนพาไปผิดทาง หรือส่วนไหนรับผิดชอบ | เลือก [Sequence, Flow หรือ Block ตามคำถาม](diagrams.md) ใส่เลขขั้นเมื่อมีลำดับ แล้วชี้ให้เห็นว่าขั้นไหนเปลี่ยนผล |
| ผู้ใช้เห็นอะไรต่างไป | เทียบภาพจากหน้าที่โหลดข้อมูลแล้ว ใช้ข้อมูล หน้าจอ ภาษา ธีม และขนาดเท่ากันทั้งสองฝั่ง ระบุ SHA ฝั่งเดิมและติดป้ายว่าอีกฝั่งเป็นสำเนาทดลองหรือ commit ใหม่ ใส่คำบรรยายสั้น ๆ ชี้จุดที่ต่าง |
| เป็นข้อเล็ก ๆ หรือถามยืนยัน | ตอบตรงคำถามพร้อมหลักฐานสำคัญ ข้ามภาพหรือตารางที่เล่าซ้ำ |

ใช้ ✅ ผ่านหรือปิดได้, ❌ ยังเกิด, ⚠️ ต้องตรวจต่อ และ 🧪 เฉพาะเทสต์ เท่าที่ช่วยให้กวาดตาอ่านได้เร็ว มีคำกำกับเสมอ ภาพจำลองใช้ช่วยอธิบายเท่านั้น ถ้าแนบรูปไม่ได้ ให้แสดงค่าจริงในข้อความและบอกสถานะไฟล์ ถ้า Mermaid ไม่แสดง ให้ส่งลำดับเหตุการณ์แบบข้อความหรือภาพที่เรนเดอร์และตรวจแล้ว

## หนึ่งคอมเมนต์ต่อหนึ่งสาเหตุ

1. **หัวข้อ** เขียน `[P1] อาการและผลกระทบ` ยึดระดับของทีม ถ้าไม่มีเกณฑ์ ใช้ P1 สำหรับความเสียหายรุนแรง เช่น บันทึกข้อมูลผิด, P2 สำหรับบั๊กบางเงื่อนไข และ P3 สำหรับข้อสังเกตเล็กน้อย บอกแยกว่าต้องแก้ก่อน merge หรือไม่ หากปล่อยไว้จะเกิดอะไรขึ้น
2. **เคสเล็กที่สุด** เล่าที่มาสั้น ๆ แล้วระบุข้อมูลตั้งต้น ลำดับ ผลจริงและค่าที่ควรได้ ถ้าอ้างพฤติกรรมเดิมของส่วนอื่น ให้ลิงก์ข้อกำหนดหรือเธรดที่อธิบายว่าทำไมต้องรักษาไว้
3. **ตำแหน่ง** แยกจุดที่เห็นอาการ ต้นเหตุ และจุดแก้เมื่ออยู่คนละที่ ระบุ repo, ไฟล์, ฟังก์ชัน, ช่วงบรรทัดบน commit ที่ตรวจ และต้องเพิ่มก่อนหรือหลัง แทนที่ หรือลบตรงไหน ใช้ชื่อ job, table และ column จริง ตรวจตาม [วิธียืนยันตำแหน่งและโค้ด](patch-verification.md)
4. **วิธีแก้และผลทดสอบ** ใส่เฉพาะโค้ดหรือ SQL ที่ลองแล้วตรงกับข้อเสนอ ระบุผลก่อนและหลังจากข้อมูลเดียวกัน เคสที่ควรทำงานเหมือนเดิม และขอบเขตที่ยังไม่ได้ทดสอบ แยกผลจากการรันเอง การอ่านโค้ด CI และที่ทีมรายงานจาก UAT ถ้ายังเทสไม่ได้ ให้ชี้จุด สาเหตุ แนวทาง และวิธีตรวจต่อโดยไม่ใส่ patch
5. **ประสิทธิภาพ** เมื่อเกี่ยวข้อง ให้สรุปขนาดข้อมูล สภาพแวดล้อม ช่วงที่วัด รอบปัจจุบัน เป้าหมาย และจุดดู log หรือจุดที่ควรเพิ่ม ถ้าเลือกทำเฉพาะรายการที่เปลี่ยน ต้องบอกวิธีกู้รายการที่เขียนพลาดด้วย ดู [การทดสอบตามกรณี](review-checks.md)
6. **ตรวจรับ** ปิดด้วยขั้นตอนและค่าที่ควรเห็น ถ้าส่งต่อ ให้บอกสิ่งที่ฝั่งนี้ทำแล้ว ทีมที่รับต่อ ฟังก์ชันและจังหวะที่ต้องเรียก ลำดับ deploy ถ้าจำเป็น และเคสที่ใช้ปิดงาน

สอดภาพตรงคำอธิบายที่เกี่ยวข้อง ให้เห็นข้อเสนอ ผลทดสอบ ข้อจำกัด และเกณฑ์ตรวจรับทันที แนบ patch ยาว ตาราง benchmark หรือเคสเสริมเป็นไฟล์ ใช้ `<details>` ได้เฉพาะส่วนเสริม หลีกเลี่ยง `<summary>`

## ตัวอย่างเมื่อยังยืนยันไม่ได้

**🧪 ควรเพิ่มเทสต์ SQL แต่ยังไม่มีหลักฐานว่าสูตรคำนวณผิด** ชุดทดสอบฐานข้อมูลถูกข้าม รอบนี้จึงยืนยันได้เฉพาะผลที่คำนวณในแอปครับ แนะนำให้ตรวจว่าเทสต์สร้างคอลัมน์ที่สูตรอ่านครบ แล้วรันเคสที่มีทั้งรายการมีราคาและไม่มีราคา หลัง deploy ให้ตรวจยอดที่บันทึกไว้อีกครั้งเมื่อ job คำนวณรอบใหม่เสร็จ

## ตัวอย่างคอมเมนต์ที่มีผลทดสอบ

ดู [ตัวอย่างยอดออเดอร์ที่ถูกเขียนทับ](examples/order-review.md) เมื่อต้องอธิบายงานซ้อน มีเลขขั้นตรงกันทั้งสองภาพ พร้อมจุดอ่าน จุดแก้ และ patch ที่ทดสอบแล้ว ใช้เฉพาะข้อมูลที่ตรวจได้จากงานปัจจุบันในคอมเมนต์จริง

## Follow-up and delivery

- When the user asks to improve wording, update the existing draft in place. Reuse the original thread for the same cause, even if outdated, when a pending reply is supported and requested. State which exact case closed or remains reproducible, at which commit, with the before/after observation. Open a new thread only for a different cause. A short reply can suffice, e.g. “ปิดข้อนี้ได้ครับ ที่ `<sha>` เลือกชื่ออย่างเดียวแล้วเปิดไฟล์ CSV และ XLSX พบ 1 คอลัมน์ทั้งคู่ จากเดิม 8 คอลัมน์ ผมทดสอบผ่านตัวสร้างไฟล์ในเครื่อง ยังไม่ได้ลองหลัง deploy ครับ”
- Before writing, verify that the selected action saves a draft. Use the existing pending review for that PR when appropriate. Preserve unrelated drafts. Never substitute an instant comment, public reply, approval or request for changes. When draft support, account, SHA or location cannot be verified, keep that text in chat and report why.
- Include useful, sanitized evidence per issue when authorized and supported, especially actual before/after screenshots, test output or a reproducible patch. Label mockups and local captures. Check audience and upload visibility first. Do not expose private data, credentials or local paths. If an upload would publish independently of a pending review, keep the file local and link it in chat.
- Reopen saved drafts or read them back. Verify author, PR, commit, anchor, text, rendered diagram, attachment links, count and Pending state as available. Report discrepancies. On timeout or partial success, reconcile existing drafts before any retry. Never duplicate, discard or submit unrelated work. If publication was explicitly requested, check exactly what would be sent before submission and verify the resulting state.
- Return direct links when available. Distinguish chat-only drafts, verified Pending, submitted comments and uncertain delivery. Give any remaining draft text to the user. “ปิดได้” is a technical recommendation and leaves the thread state unchanged.
