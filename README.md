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
