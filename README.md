# Barcha fanlar to'garagi boti

## Ishga tushirish (Windows)

1. https://python.org saytidan Python o'rnating. O'rnatishda **Add Python to PATH** belgisini qo'ying.
2. Telegram'da @BotFather ga `/newbot` yuboring va token oling.
3. `sozlama.namuna.txt` faylidan nusxa olib, nomini `sozlama.txt` qiling. Tokenni `BOT_TOKEN=` dan keyin yozing va saqlang.
4. Shu papkada terminal oching (papka manzil qatoriga `cmd` yozib, Enter bosing):

```
py -m pip install -r requirements.txt
py bot.py
```

5. Botga `/id` yuboring. Chiqqan raqamni `sozlama.txt` dagi `ADMIN_ID=` dan keyin yozing.
6. Terminalda Ctrl+C bosib to'xtating va `py bot.py` bilan qayta yoqing.

Endi `/admin` buyrug'i faqat sizda ishlaydi.

## Bilib qo'ying

- Kompyuter o'chsa yoki oyna yopilsa, bot ham to'xtaydi. Doim ishlashi uchun server (VPS) kerak.
- `DARS_SOATI=9` - kunlik dars yuboriladigan soat (O'zbekiston vaqti).
- Hamma ma'lumot `togarak.db` faylida. Vaqti-vaqti bilan nusxasini saqlang.
- `darslar.json` faqat birinchi ishga tushishda o'qiladi. Keyin darslarni `/admin` orqali qo'shing.
- `sozlama.txt` faylini hech kimga bermang: unda token bor. `.gitignore` uni `git` orqali yuklashdan saqlaydi, lekin GitHub saytiga qo'lda yuklasangiz, o'zingiz tashlab keting.

## Railway'da ishga tushirish

1. New Project - GitHub Repository - shu repo.
2. Variables (BOT_TOKEN va kalitlarni hech kimga yubormang):
   - `BOT_TOKEN`, `ADMIN_ID`
   - `DB_PATH=/data/togarak.db`
   - `ANTHROPIC_API_KEY` (avtomatik dars tuzish uchun), `AI_MODEL` (ixtiyoriy, standart claude-haiku-4-5)
   - `KARTA` (karta raqami), `KARTA_EGASI` (ism-familiya)
   - `DARS_NARX=1000` (yangi dars narxi), `BEPUL_DARS=2` (bepul darslar soni)
   - ixtiyoriy: `TUSHUN_NARX=500`, `MAVZU_NARX=2000`, `STREAK_KUN=7`
3. Servisga Volume ulang, Mount path: `/data`. Usiz har yangilanishda ma'lumotlar o'chadi.
4. Bot bir vaqtda faqat bitta joyda ishlasin.

## To'lov
Foydalanuvchi «Balans» orqali summa tanlaydi, kartaga o'tkazadi va chek rasmini yuboradi.
Chek sizga keladi: ✅ Tasdiqlash bosilsa balansga tushadi. Qo'lda berish: `/bal USER_ID SUMMA`.

## Avto dars
/admin - 🤖 Avto dars: fan, daraja, keyin mavzularni (har biri yangi qatorda) yozing.

## Narxlar (hammasi pullik)
- Dars: `NARX_BOSHLANGICH=5000`, `NARX_ORTA=7000`, `NARX_ABITURIYENT=10000` (dars narxiga test va vazifalar kiradi)
- «Tushunmadim» bepul (har dars uchun bir marta tuziladi va hammaga ko'rsatiladi); mavzu buyurtma: `MAVZU_NARX=10000`
- Ustoz: `USTOZ_PAKET_SAVOL=10` ta savol = `USTOZ_PAKET_NARX=5000` so'm
- Admin hamma narsani bepul ko'radi.

## Darajalar
Boshlang'ich (1-4), O'rta maxsus (5-11), Abituriyent. O'quvchi sinfini tanlaydi va profilda o'zgartiradi.
Abituriyent darslari chuqur, 10 ta qiyin test va 5 ta vazifa (javobni bot tekshiradi).

## Reja bo'yicha darslar
/admin - 📚 Reja bo'yicha darslar: fan va darajani tanlang, `mavzular.py` dagi yo'q darslar tuziladi.

## Video darslar
/admin - 🎬 Video qo'shish: darsni tanlang, video fayl yuboring yoki havola yozing. Videosi yo'q abituriyent darsida
«Video darslarni qidirish» tugmasi (YouTube qidiruvi) chiqadi.

## Tillar (Ingliz va Rus)
- «🗣 Lug'at» (20 ta so'z: talaffuz, misol, tarjima) va «💬 So'zlashgich» (16 ta tayyor ibora) to'plamlari: reja bo'yicha tuziladi, testlar avtomatik (so'z-tarjima, tarjima-so'z, bo'sh joyni to'ldirish).
- «🗣 Suhbat»: rolli suhbat mashqi (restoran, aeroport, do'kon va h.k.), xatolarni tuzatadi. Ustoz paketidan yechiladi.
- Rus tili: «Rus tilini noldan» darslari.

## Video avtomatik topish (ixtiyoriy)
`YOUTUBE_API_KEY` (Google Cloud - YouTube Data API v3, bepul kvota) qo'ysangiz, dars ochilganda mos video topilib biriktiriladi
(har dars uchun bir marta). Admin istasa o'z videosini «🎬 Video qo'shish» orqali almashtiradi.

## Til o'rganish (alohida bo'lim)
Menyuda «🌍 Til o'rganish»: Ingliz, Rus, Turk, Turkman, Tojik, Qozoq, Koreys, Xitoy, Arab tillari. Har til 17 ta dars/to'plam
(alifbo va talaffuz, salomlashish, sonlar, fe'llar, lug'at, tayyor iboralar). Har bir dars `NARX_TIL=15000` so'm.
Tuzish: /admin - 📚 Reja bo'yicha darslar - 🌍 ... kursi.

Bot foydalanuvchiga doim «siz» deb murojaat qiladi.
