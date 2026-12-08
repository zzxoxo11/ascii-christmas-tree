# ASCII Christmas Tree

ต้นคริสต์มาส 3 มิติที่วาดด้วยตัวอักษร ASCII พร้อมเลข 2026 ด้านหลัง

ตอนจบ: กล้องซูมเข้าดาว (ดาวห้าแฉกสีเหลืองแบบมีสัน) ทุกอย่างค่อยๆ หายไปเหลือดาวหมุนอยู่ → ดาวตกลงมาติดใต้กระดุมบนกระดานบ่า ทบ. (แผ่นหนาแบบ 3 มิติ เอียง 45 องศา ด้านหน้าสีกรมท่าขอบทองลายเกลียว ด้านหลังผ้าแดงมีคลิปเหล็ก หมุนให้เห็นทั้งสองด้าน) →
CONGRATULATIONS พร้อมพลุ → กระดานบ่าเลื่อนขึ้นด้านบน (ขนาดเท่าเดิม) แล้วคำอวยพรนายทหารใหม่ค่อยๆ พิมพ์ขึ้นมาเป็นตัว pixel (ค้างหน้านี้ไว้ กระดานยังหมุนและพลุยังยิงต่อ)

เพลง 3 เพลงเปลี่ยนตามฉาก ต้องใส่ไฟล์เพลงเองในโฟลเดอร์ `music/` — ดู [music/README.md](music/README.md)

- `index.html` — เวอร์ชันเว็บ ใช้ได้ทั้งมือถือและคอม
- `christmas_tree.py` — เวอร์ชันเดสก์ท็อป: `pip install numpy pygame-ce` แล้วรัน `python christmas_tree.py`

เว็บ: https://zzxoxo11.github.io/ascii-christmas-tree/ (ติดตั้งเป็นแอปได้จากเมนู "เพิ่มลงในหน้าจอโฮม" และเปิดแบบออฟไลน์ได้)

ดูตอนจบเลย: เปิด `index.html#t20` · คีย์บอร์ด/รีโมต: ลูกศรหมุนและเอียง, `+` `-` ซูม

ลากเพื่อหมุน (ตอนจบลากเพื่อหมุนกระดานบ่า) · แตะลูกฉลามที่มุมขวาล่าง (หรือกด `B`) 🦈 · ซูมด้วยสองนิ้วหรือลูกกลิ้ง · `Space` หยุด · `R` เริ่มใหม่ · `M` เพลง · `S` บันทึกภาพ

## My Valentine 🌹

`flowers/index.html` — a 3D bouquet of roses (modelled and lit with WebGL) that opens petal by petal, redrawn every frame as colored ASCII, with a soft music-box version of Pachelbel's Canon synthesised in the browser. Works on phones, tablets and desktops.

Live: https://zzxoxo11.github.io/ascii-christmas-tree/flowers/

Drag to rotate · pinch / scroll to zoom · tap for hearts · `M` music · `R` replay · arrow keys also rotate. The first tap starts the music (browsers block autoplay).
