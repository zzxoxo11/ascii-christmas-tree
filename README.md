# ASCII Christmas Tree

ต้นคริสต์มาส 3 มิติที่วาดด้วยตัวอักษร ASCII แล้วซูมเข้าไปที่ดาว เครื่องหมาย 17 เหล่าทหารบกไทยหล่นลงมาหมุนรอบดาว ดาวตกลงบนอินทรธนู พร้อมพลุและคำ CONGRATULATIONS จากนั้นเครื่องหมายเหล่ากลับมาหมุนรอบอินทรธนู

เพลงประกอบแบบ 8-bit: All I Want for Christmas Is You ตอนต้นไม้ แล้วเปลี่ยนเป็นบุพเพสันนิวาส (TU Symphony Orchestra) ตอนซูมเข้าดาว (`music/`)

- `index.html` — เวอร์ชันเว็บ ใช้ได้ทั้งมือถือและคอม
- `christmas_tree.py` — เวอร์ชันเดสก์ท็อป: `pip install numpy pygame-ce` แล้วรัน `python christmas_tree.py`

เว็บ: https://zzxoxo11.github.io/ascii-christmas-tree/ (ติดตั้งเป็นแอปได้จากเมนู "เพิ่มลงในหน้าจอโฮม" และเปิดแบบออฟไลน์ได้)

คีย์บอร์ด/รีโมต: ลูกศรหมุนและเอียง, `+` `-` ซูม

ปุ่ม ⋮ มุมขวาบน: เพลง · เริ่มใหม่ · เต็มจอ · บันทึกภาพ · แตะจอเพื่อซ่อน/แสดงปุ่ม

ลากเพื่อหมุน (ต้นไม้ ดาว อินทรธนู วงเครื่องหมายเหล่า) · ซูมด้วยสองนิ้วหรือลูกกลิ้งได้ทุกฉาก · แตะเครื่องหมายเหล่าเพื่อดูชื่อ · `Space` หยุด · `R` เริ่มใหม่ · `M` เพลง · `S` บันทึกภาพ · `F` เต็มจอ

มือถือบางเครื่องจะเปิดเสียงหลังแตะจอครั้งแรก

## My Valentine 🌹

`flowers/index.html` — a 3D bouquet of roses (modelled and lit with WebGL) that opens petal by petal, redrawn every frame as colored ASCII, with a soft music-box version of Pachelbel's Canon synthesised in the browser. Works on phones, tablets and desktops.

Live: https://zzxoxo11.github.io/ascii-christmas-tree/flowers/

Drag to rotate · pinch / scroll to zoom · tap for hearts · `M` music · `R` replay · arrow keys also rotate. The first tap starts the music (browsers block autoplay).
