# ASCII Christmas Tree

การ์ดแสดงความยินดีกับนายทหารใหม่ เริ่มจากต้นคริสต์มาสที่วาดด้วยตัวอักษร ASCII แล้วซูมเข้าไปที่ดาว ดาวลอดซุ้มกระบี่แล้วตกลงบนกระดานบ่าร้อยตรี มีเครื่องหมายเหล่าสีทอง 11 เหล่าล้อมรอบ จากนั้นตัวอักษรระเบิดออก ทุกอย่างกลายเป็นโมเดล 3 มิติบนลานหินตอนกลางคืน พร้อมพลุที่ส่องแสงลงบนฉาก

เพลงประกอบแบบ 8-bit: All I Want for Christmas Is You ตอนต้นไม้ แล้วเปลี่ยนเป็นบุพเพสันนิวาส (TU Symphony Orchestra) ตอนซูมเข้าดาว (`music/`)

- `index.html` — เวอร์ชันเว็บ ใช้ได้ทั้งมือถือและคอม
- `christmas_tree.py` — เวอร์ชันเดสก์ท็อปแบบแรก (17 เหล่า ตัวอักษรล้วน): `pip install numpy pygame-ce` แล้วรัน `python christmas_tree.py`

เว็บ: https://zzxoxo11.github.io/ascii-christmas-tree/ (ติดตั้งเป็นแอปได้จากเมนู "เพิ่มลงในหน้าจอโฮม" และเปิดแบบออฟไลน์ได้)

คีย์บอร์ด/รีโมต: ลูกศรหมุนและเอียง, `+` `-` ซูม

ปุ่มจุด 3 จุดมุมขวาบน: เลือกเหล่า · เพลง · เริ่มใหม่ · เต็มจอ · บันทึกภาพ (แนวตั้งหรือแนวนอน) · แตะจอเพื่อซ่อน/แสดงปุ่ม

ลากเพื่อหมุน (ต้นไม้ ดาว กระดานบ่า วงเครื่องหมายเหล่า) · ซูมด้วยสองนิ้วหรือลูกกลิ้งได้ทุกฉาก · แตะเครื่องหมายเหล่าเพื่อขยายและบันทึกเป็นภาพ · `Space` หยุด · `R` เริ่มใหม่ · `M` เพลง · `S` บันทึกภาพ · `F` เต็มจอ

มือถือบางเครื่องจะเปิดเสียงหลังแตะจอครั้งแรก

ใช้ฟอนต์ K2D และ Saira Extra Condensed (SIL Open Font License) กับ earcut ของ Mapbox (ISC License)

## My Valentine 🌹

`flowers/index.html` — a 3D bouquet of roses (modelled and lit with WebGL) that opens petal by petal, redrawn every frame as colored ASCII, with a soft music-box version of Pachelbel's Canon synthesised in the browser. Works on phones, tablets and desktops.

Live: https://zzxoxo11.github.io/ascii-christmas-tree/flowers/

Drag to rotate · pinch / scroll to zoom · tap for hearts · `M` music · `R` replay · arrow keys also rotate. The first tap starts the music (browsers block autoplay).
