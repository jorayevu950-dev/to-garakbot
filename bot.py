"""Barcha fanlar to'garagi - Telegram bot (aiogram 3, SQLite)."""
import asyncio
import json
import logging
import os
import random
import re
import secrets
import sqlite3
import time
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.exceptions import (TelegramAPIError, TelegramBadRequest,
                                TelegramForbiddenError, TelegramRetryAfter)
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, KeyboardButton, Message,
                           ReplyKeyboardMarkup)
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / "sozlama.txt", encoding="utf-8-sig")
TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "0").strip() or 0)
DAILY_HOUR = int(os.getenv("DARS_SOATI", "9").strip() or 9)
DB_PATH = os.getenv("DB_PATH", str(BASE / "togarak.db"))
# Hammasi pullik. Dars narxi darajaga qarab (so'm):
PRICES = {1: int(os.getenv("NARX_BOSHLANGICH", "5000").strip() or 5000),
          2: int(os.getenv("NARX_ORTA", "7000").strip() or 7000),
          3: int(os.getenv("NARX_ABITURIYENT", "10000").strip() or 10000),
          4: int(os.getenv("NARX_TIL", "15000").strip() or 15000)}
CARD = os.getenv("KARTA", "").strip()
CARD_OWNER = os.getenv("KARTA_EGASI", "").strip()
API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
AI_MODEL = os.getenv("AI_MODEL", "claude-haiku-4-5").strip()
TOPUPS = [5000, 10000, 20000, 50000, 100000]
YT_KEY = os.getenv("YOUTUBE_API_KEY", "").strip()                      # video darslarni avtomatik topish (ixtiyoriy)
ORDER_PRICE = int(os.getenv("MAVZU_NARX", "10000").strip() or 10000)    # mavzu buyurtma narxi
CERT_MIN = 5                                                          # sertifikat uchun fanda kamida shuncha dars
TUTOR_PACK = int(os.getenv("USTOZ_PAKET_SAVOL", "10").strip() or 10)     # bir paketdagi savollar soni
TUTOR_PRICE = int(os.getenv("USTOZ_PAKET_NARX", "5000").strip() or 5000)  # paket narxi
BUSY = set()

TZ = timezone(timedelta(hours=5))  # O'zbekiston vaqti
LEVELS = {1: "Boshlang'ich (1-4-sinf)", 2: "O'rta maxsus (5-11-sinf)", 3: "Abituriyent", 4: "Til kursi"}
SHORT = {1: "Boshlang'ich", 2: "O'rta maxsus", 3: "Abituriyent", 4: "Til kursi"}
LANG_OF = {"Ingliz tili": "ingliz", "Rus tili": "rus"}
LANG_NOTE = {"xitoy": "Xitoy so'zlarini soddalashtirilgan iyeroglifda yoz, o'qilishini pinyin (ohang belgilari bilan) va o'zbekcha ko'rinishda ber.",
             "koreys": "Koreys so'zlarini Hangul'da yoz, o'qilishini romanizatsiya va o'zbekcha ko'rinishda ber.",
             "arab": "Arabcha so'zlarni harakatlar bilan yoz, o'qilishini transliteratsiya va o'zbekcha ko'rinishda ber.",
             "rus": "Rus so'zlarida urg'u o'rnini ko'rsat.",
             "tojik": "Tojikcha so'zlarni kirill yozuvida yoz.", "qozoq": "Qozoqcha so'zlarni kirill yozuvida yoz.",
             "turkman": "Turkmancha so'zlarni lotin yozuvida yoz.", "turk": "Turkcha so'zlarni lotin yozuvida yoz."}
TIL_SUBJECTS = []


def lang_flag(name):
    return {"ingliz": "🇬🇧", "rus": "🇷🇺", "turk": "🇹🇷", "turkman": "🇹🇲", "tojik": "🇹🇯", "qozoq": "🇰🇿", "koreys": "🇰🇷",
            "xitoy": "🇨🇳", "arab": "🇸🇦"}.get(LANG_OF.get(name, ""), "🌍")


def price_of(level):
    return PRICES.get(level or 2, PRICES[2])


def grade_label(u):
    if u["level"] == 3:
        return "Abituriyent"
    return f"{u['grade']}-sinf" if u["grade"] else (LEVELS.get(u["level"]) or "tanlanmagan")
SUBJECTS = ["Matematika", "Ona tili", "Ingliz tili", "Rus tili", "Tarix",
            "Fizika", "Kimyo", "Biologiya", "Geografiya", "Informatika"]
POINTS = 10
LETTERS = "ABCDEF"

router = Router()


# ---------- Baza ----------
db = sqlite3.connect(DB_PATH)
db.row_factory = sqlite3.Row


def rows(sql, *args):
    return db.execute(sql, args).fetchall()


def one(sql, *args):
    return db.execute(sql, args).fetchone()


def run(sql, *args):
    with db:
        return db.execute(sql, args)


def init_db():
    db.executescript("""
    CREATE TABLE IF NOT EXISTS subjects(id INTEGER PRIMARY KEY, name TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS lessons(id INTEGER PRIMARY KEY, subject_id INT,
        level INT, title TEXT, body TEXT);
    CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY, lesson_id INT,
        text TEXT, options TEXT, note TEXT);
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT,
        level INT, daily INT DEFAULT 0, bal INT DEFAULT 0,
        streak INT DEFAULT 0, last_day TEXT, grade INT, tq INT DEFAULT 0);
    CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, lesson_id INT, q TEXT, a TEXT, sol TEXT);
    CREATE TABLE IF NOT EXISTS wrong(user_id INT, question_id INT, ts INT,
        UNIQUE(user_id, question_id));
    CREATE TABLE IF NOT EXISTS tutor_use(user_id INT, day TEXT, n INT DEFAULT 0, UNIQUE(user_id, day));
    CREATE TABLE IF NOT EXISTS quizstate(user_id INTEGER PRIMARY KEY, data TEXT);
    CREATE TABLE IF NOT EXISTS explain(lesson_id INTEGER PRIMARY KEY, body TEXT);
    CREATE TABLE IF NOT EXISTS points(user_id INT, question_id INT, pts INT,
        ts INT, wk INT, UNIQUE(user_id, question_id, wk));
    CREATE TABLE IF NOT EXISTS unlocked(user_id INT, lesson_id INT, paid INT,
        ts INT, UNIQUE(user_id, lesson_id));
    CREATE TABLE IF NOT EXISTS pays(id INTEGER PRIMARY KEY, user_id INT, amount INT,
        status TEXT, ts INT);
    CREATE TABLE IF NOT EXISTS done(user_id INT, lesson_id INT,
        UNIQUE(user_id, lesson_id));
    CREATE TABLE IF NOT EXISTS duels(id INTEGER PRIMARY KEY, code TEXT UNIQUE,
        lesson_id INT, a INT, a_score INT, b INT, b_score INT,
        qids TEXT, ts INT);
    CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
    """)
    for tbl, col in (("users", "streak INT DEFAULT 0"), ("users", "last_day TEXT"), ("users", "bal INT DEFAULT 0"),
                     ("users", "grade INT"), ("users", "tq INT DEFAULT 0"),
                     ("lessons", "video_id TEXT"), ("lessons", "video_url TEXT"),
                     ("subjects", "kind TEXT DEFAULT 'maktab'")):
        try:
            db.execute(f"ALTER TABLE {tbl} ADD COLUMN {col}")
            db.commit()
        except sqlite3.OperationalError:
            pass
    from mavzular import TIL_LANGS
    LANG_OF.update(TIL_LANGS)
    TIL_SUBJECTS[:] = list(TIL_LANGS)
    with db:
        for name in SUBJECTS:
            db.execute("INSERT OR IGNORE INTO subjects(name) VALUES(?)", (name,))
        for name in TIL_SUBJECTS:
            db.execute("INSERT OR IGNORE INTO subjects(name) VALUES(?)", (name,))
            db.execute("UPDATE subjects SET kind='til' WHERE name=?", (name,))
    # Eski qisqa namuna darslar endi kerak emas: o'chiramiz (sotib olinganlari qoladi)
    if not one("SELECT 1 FROM meta WHERE k='seed_clean'"):
        p = BASE / "darslar.json"
        if p.exists():
            with db:
                for d in json.loads(p.read_text(encoding="utf-8")):
                    for l in db.execute("SELECT l.id FROM lessons l JOIN subjects s ON s.id=l.subject_id WHERE s.name=? AND l.title=? "
                                        "AND l.id NOT IN (SELECT lesson_id FROM unlocked)", (d["fan"], d["mavzu"])).fetchall():
                        db.execute("DELETE FROM questions WHERE lesson_id=?", (l[0],))
                        db.execute("DELETE FROM lessons WHERE id=?", (l[0],))
        run("INSERT OR REPLACE INTO meta VALUES('seed_clean','1')")


def add_question(lesson_id, text, options, note):
    """options[0] har doim to'g'ri javob; ko'rsatishda aralashtiriladi."""
    db.execute("INSERT INTO questions(lesson_id,text,options,note) VALUES(?,?,?,?)",
               (lesson_id, text, json.dumps(options, ensure_ascii=False), note))


def get_lesson(lid):
    return one("SELECT l.*, s.name subject FROM lessons l "
               "JOIN subjects s ON s.id=l.subject_id WHERE l.id=?", lid)


def save_user(user):
    run("INSERT INTO users(id,name) VALUES(?,?) "
        "ON CONFLICT(id) DO UPDATE SET name=excluded.name",
        user.id, user.first_name[:40])
    return one("SELECT * FROM users WHERE id=?", user.id)


def week_start():
    now = datetime.now(TZ)
    monday = (now - timedelta(days=now.weekday())).replace(
        hour=0, minute=0, second=0, microsecond=0)
    return int(monday.timestamp())


# ---------- Tugmalar ----------
def ikb(*lines):
    def btn(t, c):
        if c.startswith("http"):
            return InlineKeyboardButton(text=t, url=c)
        return InlineKeyboardButton(text=t, callback_data=c)
    return InlineKeyboardMarkup(inline_keyboard=[[btn(t, c) for t, c in line] for line in lines])


def grade_kb():
    kb = [[(f"{n}-sinf", f"gr:{n}") for n in range(a, min(a + 4, 12))] for a in (1, 5, 9)]
    kb[-1] = [("9-sinf", "gr:9"), ("10-sinf", "gr:10"), ("11-sinf", "gr:11")]
    kb.append([("🎓 Abituriyent", "gr:0")])
    return ikb(*kb)


def md_clean(t):
    """Matndagi Markdown belgilarini (**qalin**, # sarlavha, ---) Telegram HTML'iga aylantiradi."""
    t = escape(t or "")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t, flags=re.S)
    t = re.sub(r"(?m)^\s*#{1,6}\s*(.+?)\s*$", r"<b>\1</b>", t)
    t = re.sub(r"(?m)^\s*[-_*]{3,}\s*$", "", t)
    t = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", t)
    t = t.replace("**", "")
    t = re.sub(r"(?m)^\s*\*\s+", "• ", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


GRADE_ASK = "Sinfingizni tanlang (keyin profilda o'zgartirish mumkin):"


MENU = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[
    [KeyboardButton(text="📚 Fanlar"), KeyboardButton(text="🌍 Til o'rganish")],
    [KeyboardButton(text="🧑‍🏫 Ustoz"), KeyboardButton(text="🗣 Suhbat")],
    [KeyboardButton(text="✍️ Mavzu buyurtma"), KeyboardButton(text="🔁 Xatolarim")],
    [KeyboardButton(text="🏆 Reyting"), KeyboardButton(text="👤 Profil")],
    [KeyboardButton(text="💳 Balans")]])
MENU_TEXTS = {b.text for row in MENU.keyboard for b in row} | {"⚙️ Admin"}


ADMIN_MENU = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=MENU.keyboard + [[KeyboardButton(text="⚙️ Admin")]])


def menu(uid):
    return ADMIN_MENU if uid == ADMIN_ID else MENU


def levels_kb(prefix):
    return ikb(*[[(name, f"{prefix}:{n}")] for n, name in LEVELS.items()])


def lesson_view(lesson):
    body = lesson["body"] if lesson["title"].startswith(WS_PREFIX) else md_clean(lesson["body"])
    text = (f"<b>{escape(lesson['subject'])}: {escape(lesson['title'])}</b>\n\n{body}")
    if len(text) > 4000:
        text = text[:text.rfind("\n", 0, 3990)] if lesson["title"].startswith(WS_PREFIX) else text[:3990] + "…"
    lid = lesson["id"]
    kb = []
    has_vid = bool(lesson["video_id"] or (lesson["video_url"] and lesson["video_url"] != "-"))
    if lesson["video_id"]:
        kb.append([("🎬 Video dars", f"vid:{lid}")])
    elif has_vid:
        kb.append([("🎬 Video dars", lesson["video_url"])])
    nt = one("SELECT COUNT(*) n FROM tasks WHERE lesson_id=?", lid)["n"]
    kb.append([("📝 Testni boshlash", f"test:{lid}")])
    if nt:
        kb.append([(f"🧩 Qiyin vazifa ({nt} ta)", f"hw:{lid}")])
    kb.append([("🤔 Tushunmadim", f"ex:{lid}"), ("⚔️ Bellashuv", f"duel:{lid}")])
    if lesson["level"] == 3 and not has_vid:
        from urllib.parse import quote
        q = quote(f"{lesson['subject']} {lesson['title']} dars o'zbek tilida")
        kb.append([("🔎 Video darslarni qidirish", f"https://www.youtube.com/results?search_query={q}")])
    return text, ikb(*kb)


async def ensure_video(lesson):
    """Darsga video biriktirilmagan bo'lsa, YouTube'dan eng mos videoni topib saqlaydi (bir marta)."""
    if not lesson or lesson["video_id"] or lesson["video_url"] or not YT_KEY:
        return lesson
    import aiohttp
    title = lesson["title"].split(":", 1)[-1].strip()
    extra = "so'zlar o'rganish" if lesson["title"].startswith(("Lug'at:", "So'zlashgich:")) else "dars"
    q = f"{lesson['subject']} {title} {extra}"
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as ses:
            async with ses.get("https://www.googleapis.com/youtube/v3/search", params={
                    "part": "snippet", "type": "video", "maxResults": 1, "q": q, "key": YT_KEY, "safeSearch": "strict",
                    "videoEmbeddable": "true", "videoDuration": "medium", "regionCode": "UZ", "relevanceLanguage": "uz"}) as r:
                data = await r.json()
        if r.status != 200:
            logging.warning("YouTube xatosi: %s", str(data)[:150])
            return lesson
        items = data.get("items") or []
        url = "https://www.youtube.com/watch?v=" + items[0]["id"]["videoId"] if items else "-"
        run("UPDATE lessons SET video_url=? WHERE id=?", url, lesson["id"])
        return get_lesson(lesson["id"])
    except Exception as exc:  # noqa: BLE001
        logging.warning("Video qidirishda xato: %s", exc)
        return lesson


@router.callback_query(F.data.startswith("vid:"))
async def send_video(c: CallbackQuery):
    lid = int(c.data.split(":")[1])
    l = one("SELECT video_id FROM lessons WHERE id=?", lid)
    if not l or not l["video_id"] or not (c.from_user.id == ADMIN_ID or is_open(c.from_user.id, lid)):
        await c.answer("Video topilmadi.", show_alert=True)
        return
    await c.answer()
    try:
        await c.message.answer_video(l["video_id"], protect_content=True)
    except TelegramAPIError:
        await c.message.answer("Videoni yuborib bo'lmadi.")


# ---------- Foydalanuvchi ----------
class Quiz(StatesGroup):
    active = State()


@router.message(CommandStart())
async def start(m: Message, command: CommandObject, state: FSMContext):
    await state.clear()
    user = save_user(m.from_user)
    arg = command.args or ""
    if arg.startswith("d_"):
        await join_duel(m, arg[2:], state)
        return
    await m.answer(f"Salom, {escape(m.from_user.first_name)}! 👋\n"
                   "Bu yerda darslar o'qiysiz, test va vazifalar yechasiz, kerak bo'lsa Ustozdan so'raysiz.",
                   reply_markup=menu(m.from_user.id))
    if not user["level"] and m.from_user.id != ADMIN_ID:
        await m.answer(GRADE_ASK, reply_markup=grade_kb())


@router.message(Command("id"))
async def my_id(m: Message):
    await m.answer(f"Sizning ID raqamingiz: <code>{m.from_user.id}</code>")


@router.callback_query(F.data.startswith("gr:"))
async def set_grade(c: CallbackQuery):
    save_user(c.from_user)
    g = int(c.data.split(":")[1])
    level = 3 if g == 0 else 1 if g <= 4 else 2
    run("UPDATE users SET level=?, grade=? WHERE id=?", level, g or None, c.from_user.id)
    await c.answer("Saqlandi")
    await c.message.edit_text(f"Tanlandi: <b>{'Abituriyent' if g == 0 else f'{g}-sinf'}</b> ✅\n"
                              "Endi «📚 Fanlar» tugmasini bosing.")


@router.message(F.text == "📚 Fanlar")
async def show_subjects(m: Message, state: FSMContext):
    await state.clear()
    user = save_user(m.from_user)
    admin_view = m.from_user.id == ADMIN_ID
    if not user["level"] and not admin_view:
        await m.answer(GRADE_ASK, reply_markup=grade_kb())
        return
    if admin_view:
        subs = rows("SELECT s.id, s.name, COUNT(l.id) n FROM subjects s LEFT JOIN lessons l "
                    "ON l.subject_id=s.id WHERE COALESCE(s.kind,'maktab')!='til' GROUP BY s.id ORDER BY s.id")
        head = "Fanni tanlang (admin: hamma darajalar):"
    else:
        subs = rows("SELECT s.id, s.name, COUNT(l.id) n FROM subjects s LEFT JOIN lessons l "
                    "ON l.subject_id=s.id AND l.level=? WHERE COALESCE(s.kind,'maktab')!='til' GROUP BY s.id ORDER BY n=0, s.id", user["level"])
        head = f"Fanni tanlang ({grade_label(user)}):"
    if not admin_view:
        subs = [x for x in subs if x["n"]]
        if not subs:
            await m.answer(f"📚 {grade_label(user)} uchun darslar tayyorlanmoqda. Tez orada paydo bo'ladi.\n"
                           "Hozir «🧑‍🏫 Ustoz» yoki «🗣 Suhbat» dan foydalanishingiz mumkin.")
            return
    await m.answer(head, reply_markup=ikb(
        *[[(f"{s['name']} ({s['n']} dars)" if s["n"] else f"{s['name']} (hali dars yo'q)",
            f"sub:{s['id']}")] for s in subs]))


PAGE = 8


def lessons_page(uid, sid, level, page):
    q = ("SELECT l.id, l.title, l.level, d.user_id done, u.user_id op FROM lessons l "
         "LEFT JOIN done d ON d.lesson_id=l.id AND d.user_id=? "
         "LEFT JOIN unlocked u ON u.lesson_id=l.id AND u.user_id=? WHERE l.subject_id=? ")
    if level:
        items = rows(q + "AND l.level=? ORDER BY l.id", uid, uid, sid, level)
    else:                                   # admin: hamma darajalar
        items = rows(q + "ORDER BY l.level, l.id", uid, uid, sid)
    pages = max(1, -(-len(items) // PAGE))
    page = min(max(page, 0), pages - 1)
    kb = [[(("✅ " if i["done"] else "📖 " if i["op"] else "🔒 ") + ("" if level else f"[{SHORT[i['level']][:4]}] ") + i["title"][:48].replace("Lug'at:", "🗣 Lug'at:").replace("So'zlashgich:", "💬 So'zlashgich:"),
            f"les:{i['id']}")]
          for i in items[page * PAGE:(page + 1) * PAGE]]
    nav = []
    if page > 0:
        nav.append(("◀️", f"lp:{sid}:{page - 1}:{level or 0}"))
    if page < pages - 1:
        nav.append(("▶️", f"lp:{sid}:{page + 1}:{level or 0}"))
    if nav:
        kb.append(nav)
    return items, ikb(*kb), page, pages


@router.callback_query(F.data.startswith("sub:"))
async def show_lessons(c: CallbackQuery):
    user = save_user(c.from_user)
    sid = int(c.data.split(":")[1])
    lv = user["level"] if c.from_user.id != ADMIN_ID else None
    items, kb, _, _ = lessons_page(user["id"], sid, lv, 0)
    if not items:
        await c.answer("Bu fanda darslar tayyorlanmoqda.", show_alert=True)
        return
    await c.answer()
    note = "" if not user["level"] else f" — narxi {price_of(user['level'])} so'm"
    await c.message.answer(f"Darsni tanlang:\n(📖 ochilgan, 🔒 yangi{note})", reply_markup=kb)


@router.callback_query(F.data.startswith("lp:"))
async def lessons_nav(c: CallbackQuery):
    user = save_user(c.from_user)
    parts = c.data.split(":")
    sid, page = parts[1], parts[2]
    lv = int(parts[3]) if len(parts) > 3 else 0
    if not lv:
        lv = user["level"] if c.from_user.id != ADMIN_ID else None
    items, kb, _, _ = lessons_page(user["id"], int(sid), lv, int(page))
    await c.answer()
    try:
        await c.message.edit_reply_markup(reply_markup=kb)
    except TelegramBadRequest:
        pass


def is_open(uid, lid):
    return bool(one("SELECT 1 FROM unlocked WHERE user_id=? AND lesson_id=?", uid, lid))


def unlock(uid, lid, paid):
    run("INSERT OR IGNORE INTO unlocked VALUES(?,?,?,?)", uid, lid, paid, int(time.time()))


@router.callback_query(F.data.startswith("les:"))
async def show_lesson(c: CallbackQuery):
    lid = int(c.data.split(":")[1])
    lesson = get_lesson(lid)
    if not lesson:
        await c.answer("Bu dars o'chirilgan.", show_alert=True)
        return
    user = save_user(c.from_user)
    uid = user["id"]
    if not is_open(uid, lid):
        price = price_of(lesson["level"])
        if uid == ADMIN_ID:
            unlock(uid, lid, 0)
        elif user["bal"] >= price:
            await c.answer()
            await c.message.answer(
                f"🔒 <b>{escape(lesson['title'])}</b>\nBu dars: <b>{price} so'm</b> (test va vazifalar shu narxga kiradi).\n"
                f"Balansingiz: {user['bal']} so'm.\nOchilgan darsni qayta ko'rish va test bepul.",
                reply_markup=ikb([("✅ Ochish", f"buy:{lid}")]))
            return
        else:
            await c.answer()
            await c.message.answer(
                f"🔒 <b>{escape(lesson['title'])}</b>\nBu dars: <b>{price} so'm</b> (test va vazifalar shu narxga kiradi).\n"
                f"Balansingiz: {user['bal']} so'm — yetarli emas.",
                reply_markup=ikb([("💳 Balansni to'ldirish", "bal")]))
            return
    await c.answer()
    text, kb = lesson_view(await ensure_video(lesson))
    await c.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("buy:"))
async def buy_lesson(c: CallbackQuery):
    lid = int(c.data.split(":")[1])
    lesson = get_lesson(lid)
    uid = c.from_user.id
    if not lesson:
        await c.answer("Bu dars o'chirilgan.", show_alert=True)
        return
    save_user(c.from_user)
    if not is_open(uid, lid):
        price = price_of(lesson["level"])
        ok = run("UPDATE users SET bal=bal-? WHERE id=? AND bal>=?", price, uid, price).rowcount
        if not ok:
            await c.answer("Balans yetarli emas.", show_alert=True)
            return
        unlock(uid, lid, price)
    await c.answer("Ochildi ✅")
    text, kb = lesson_view(await ensure_video(lesson))
    await c.message.answer(text, reply_markup=kb)


# ---------- Test ----------
def qs_save(uid, d):
    run("INSERT OR REPLACE INTO quizstate VALUES(?,?)", uid, json.dumps(d))


def qs_load(uid):
    r = one("SELECT data FROM quizstate WHERE user_id=?", uid)
    return json.loads(r["data"]) if r else {}


async def begin_quiz(m: Message, state: FSMContext, lesson_id, duel=None, only=None, uid=None):
    uid = uid or m.chat.id
    ids = only or [r["id"] for r in rows("SELECT id FROM questions WHERE lesson_id=?", lesson_id)]
    if not ids:
        await m.answer("Bu darsda hali test yo'q.")
        return
    random.shuffle(ids)
    ids = ids[:10]
    if duel:       # bellashuvda ikkala o'yinchiga bir xil savollar
        d0 = one("SELECT qids FROM duels WHERE id=?", duel)
        if d0 and d0["qids"]:
            ids = json.loads(d0["qids"])
        else:
            run("UPDATE duels SET qids=? WHERE id=?", json.dumps(ids), duel)
    await state.set_state(Quiz.active)
    data = {"run": secrets.token_hex(3), "ids": ids, "pos": 0,
            "score": 0, "earned": 0, "lesson": lesson_id, "duel": duel}
    await state.set_data(data)
    await ask(m, state, uid, data)


async def ask(m: Message, state: FSMContext, uid=None, d=None):
    d = d or await state.get_data()
    q = one("SELECT * FROM questions WHERE id=?", d["ids"][d["pos"]])
    if not q:
        await state.clear()
        await m.answer("Bu test o'zgartirildi. Darsni qaytadan oching.")
        return
    options = json.loads(q["options"])
    order = list(range(len(options)))
    random.shuffle(order)
    d["order"] = order
    await state.update_data(order=order)
    qs_save(uid or m.chat.id, d)
    lines = "\n".join(f"<b>{LETTERS[i]})</b> {escape(options[o])}"
                      for i, o in enumerate(order))
    await m.answer(f"Savol {d['pos'] + 1}/{len(d['ids'])}\n\n"
                   f"<b>{escape(q['text'])}</b>\n\n{lines}",
                   reply_markup=ikb([(LETTERS[i], f"ans:{d['run']}:{d['pos']}:{i}")
                                     for i in range(len(order))]))


@router.callback_query(F.data.startswith("test:"))
async def start_test(c: CallbackQuery, state: FSMContext):
    save_user(c.from_user)
    await c.answer()
    await begin_quiz(c.message, state, int(c.data.split(":")[1]), uid=c.from_user.id)


@router.callback_query(F.data.startswith("ans:"))
async def answer(c: CallbackQuery, state: FSMContext):
    _, run_id, pos, choice = c.data.split(":")
    uid = c.from_user.id
    d = await state.get_data()
    if d.get("run") != run_id:
        d = qs_load(uid)          # bot qayta ishga tushgan bo'lsa ham test davom etadi
        if d.get("run") == run_id:
            await state.set_state(Quiz.active)
            await state.set_data(d)
    if d.get("run") != run_id or d["pos"] != int(pos):
        await c.answer("Bu savol eskirgan. Testni qaytadan boshlang.")
        return
    # Avval holatni oldinga suramiz: ikki marta bosilsa ham bir marta hisoblanadi.
    right = d["order"][int(choice)] == 0
    d["pos"] += 1
    d["score"] += right
    await state.set_data(d)
    await c.answer("To'g'ri! ✅" if right else "Xato ❌")
    qid = d["ids"][int(pos)]
    try:
        if right:
            run("DELETE FROM wrong WHERE user_id=? AND question_id=?", c.from_user.id, qid)
            # Bitta savol uchun ball haftasiga bir marta beriladi.
            got = run("INSERT OR IGNORE INTO points VALUES(?,?,?,?,?)",
                      c.from_user.id, qid, POINTS, int(time.time()), week_start()).rowcount
            d["earned"] += POINTS * got
            await state.set_data(d)
        else:
            run("INSERT OR IGNORE INTO wrong VALUES(?,?,?)", c.from_user.id, qid, int(time.time()))
        qs_save(uid, d)
    except Exception:
        logging.exception("Test natijasini saqlashda xato")
    q = one("SELECT * FROM questions WHERE id=?", qid)
    if q:
        correct = json.loads(q["options"])[0]
        result = "✅ To'g'ri!" if right else f"❌ Xato. To'g'ri javob: <b>{escape(correct)}</b>"
        note = f"\n💡 {escape(q['note'])}" if q["note"] else ""
        try:
            await c.message.edit_text(f"<b>{escape(q['text'])}</b>\n\n{result}{note}")
        except TelegramBadRequest:
            pass
    if d["pos"] < len(d["ids"]):
        await ask(c.message, state, uid, d)
        return
    await state.clear()
    run("DELETE FROM quizstate WHERE user_id=?", uid)
    total = len(d["ids"])
    new_done = False
    if d["lesson"] and d["score"] * 2 >= total:
        new_done = bool(run("INSERT OR IGNORE INTO done VALUES(?,?)", c.from_user.id, d["lesson"]).rowcount)
    streak, bonus = touch_streak(c.from_user.id)
    mood = ("🏅 A'lo!" if d["score"] == total else
            "👍 Yaxshi!" if d["score"] * 2 >= total else "📖 Darsni yana bir o'qib chiqing.")
    extra = f"\n🔥 Ketma-ket: <b>{streak}</b> kun"
    await c.message.answer(f"Test tugadi: <b>{d['score']}/{total}</b>\n{mood}\n"
                           f"Yangi ball: +{d['earned']}{extra}", reply_markup=menu(c.from_user.id))
    if new_done:
        await offer_cert(c, d["lesson"])
    if d["duel"]:
        await finish_duel(c, d["duel"], d["score"])


# ---------- Bellashuv ----------
@router.callback_query(F.data.startswith("duel:"))
async def make_duel(c: CallbackQuery, state: FSMContext):
    save_user(c.from_user)
    lid = int(c.data.split(":")[1])
    if not one("SELECT 1 FROM questions WHERE lesson_id=?", lid):
        await c.answer("Bu darsda hali test yo'q.", show_alert=True)
        return
    await c.answer()
    code = secrets.token_hex(5)
    did = run("INSERT INTO duels(code,lesson_id,a,ts) VALUES(?,?,?,?)",
              code, lid, c.from_user.id, int(time.time())).lastrowid
    me = await c.bot.me()
    await c.message.answer("⚔️ Bu havolani do'stingizga yuboring:\n"
                           f"https://t.me/{me.username}?start=d_{code}\n\n"
                           "Siz esa hozir boshlaysiz:")
    await begin_quiz(c.message, state, lid, did)


async def join_duel(m: Message, code, state: FSMContext):
    duel = one("SELECT * FROM duels WHERE code=?", code)
    if not duel or not get_lesson(duel["lesson_id"]):
        await m.answer("Bellashuv topilmadi.", reply_markup=menu(m.from_user.id))
        return
    if time.time() - (duel["ts"] or 0) > 86400:
        await m.answer("Bu bellashuvning muddati (24 soat) tugagan.", reply_markup=menu(m.from_user.id))
        return
    uid = m.from_user.id
    if uid != duel["a"]:
        run("UPDATE duels SET b=? WHERE id=? AND b IS NULL", uid, duel["id"])
        duel = one("SELECT * FROM duels WHERE id=?", duel["id"])
        if duel["b"] != uid:
            await m.answer("Bu bellashuvda ikkinchi o'yinchi bor.", reply_markup=menu(m.from_user.id))
            return
    if duel["a_score" if uid == duel["a"] else "b_score"] is not None:
        await m.answer("Siz bu bellashuvda qatnashib bo'lgansiz.", reply_markup=menu(m.from_user.id))
        return
    lesson = get_lesson(duel["lesson_id"])
    await m.answer(f"⚔️ Bellashuv: <b>{escape(lesson['subject'])}, "
                   f"{escape(lesson['title'])}</b>", reply_markup=menu(m.from_user.id))
    await begin_quiz(m, state, duel["lesson_id"], duel["id"])


async def finish_duel(c: CallbackQuery, did, score):
    side = "a" if one("SELECT a FROM duels WHERE id=?", did)["a"] == c.from_user.id else "b"
    run(f"UPDATE duels SET {side}_score=? WHERE id=? AND {side}_score IS NULL", score, did)
    d = one("SELECT d.*, x.name an, y.name bn FROM duels d JOIN users x ON x.id=d.a "
            "LEFT JOIN users y ON y.id=d.b WHERE d.id=?", did)
    if d["a_score"] is None or d["b_score"] is None:
        await c.message.answer("Raqibingiz tugatgach, natijani yuboraman. ⏳")
        return
    if d["a_score"] == d["b_score"]:
        end = "🤝 Durang!"
    else:
        end = f"🏆 G'olib: {escape(d['an'] if d['a_score'] > d['b_score'] else d['bn'])}"
    text = (f"⚔️ Bellashuv natijasi\n{escape(d['an'])}: {d['a_score']}\n"
            f"{escape(d['bn'])}: {d['b_score']}\n\n{end}")
    for uid in (d["a"], d["b"]):
        try:
            await c.bot.send_message(uid, text)
        except TelegramAPIError:
            logging.warning("Natija yuborilmadi: %s", uid)


# ---------- Streak ----------
def touch_streak(uid):
    """Kunlik ketma-ketlikni yangilaydi. (streak, bonus_berildimi)"""
    u = one("SELECT streak, last_day FROM users WHERE id=?", uid)
    today = datetime.now(TZ).date()
    if u["last_day"] == today.isoformat():
        return u["streak"] or 1, False
    prev = (today - timedelta(days=1)).isoformat()
    st = (u["streak"] or 0) + 1 if u["last_day"] == prev else 1
    run("UPDATE users SET streak=?, last_day=? WHERE id=?", st, today.isoformat(), uid)
    return st, False


# ---------- Til o'rganish (alohida bo'lim) ----------
@router.message(F.text == "🌍 Til o'rganish")
async def til_menu(m: Message, state: FSMContext):
    await state.clear()
    save_user(m.from_user)
    subs = rows("SELECT s.id, s.name, COUNT(l.id) n FROM subjects s LEFT JOIN lessons l ON l.subject_id=s.id AND l.level=4 "
                "WHERE s.kind='til' GROUP BY s.id ORDER BY s.id")
    if m.from_user.id != ADMIN_ID:
        subs = [x for x in subs if x["n"]]
    if not subs:
        await m.answer("🌍 Til kurslari tayyorlanmoqda. Tez orada paydo bo'ladi.")
        return
    await m.answer("🌍 <b>Til o'rganish</b>: noldan boshlab so'zlashishgacha. Har bir kursda darslar, lug'at, tayyor iboralar va testlar bor.\n"
                   f"Har bir dars: <b>{PRICES[4]} so'm</b>.\n\nQaysi tilni o'rganasiz?",
                   reply_markup=ikb(*[[(f"{lang_flag(x['name'])} {x['name'].replace(' kursi', '')} ({x['n']} dars)", f"tl:{x['id']}")] for x in subs]))


@router.callback_query(F.data.startswith("tl:"))
async def til_lessons(c: CallbackQuery):
    user = save_user(c.from_user)
    items, kb, _, _ = lessons_page(user["id"], int(c.data.split(":")[1]), 4, 0)
    if not items:
        await c.answer("Bu kursda darslar tayyorlanmoqda.", show_alert=True)
        return
    await c.answer()
    await c.message.answer(f"Darsni tanlang (📖 ochilgan, 🔒 yangi — {PRICES[4]} so'm). Tartib bilan o'tish tavsiya etiladi:", reply_markup=kb)


# ---------- Xatolar daftari ----------
@router.message(F.text == "🔁 Xatolarim")
async def my_wrong(m: Message, state: FSMContext):
    await state.clear()
    save_user(m.from_user)
    ids = [r["question_id"] for r in rows(
        "SELECT question_id FROM wrong WHERE user_id=? ORDER BY ts DESC LIMIT 10", m.from_user.id)]
    ids = [i for i in ids if one("SELECT 1 FROM questions WHERE id=?", i)]
    if not ids:
        await m.answer("Xatolar daftari bo'sh. 👏 Test yechganingizda noto'g'ri javoblar shu yerga tushadi, "
                       "keyin ularni qayta mashq qilasiz.", reply_markup=menu(m.from_user.id))
        return
    n = one("SELECT COUNT(*) n FROM wrong WHERE user_id=?", m.from_user.id)["n"]
    await m.answer(f"🔁 Xatolar daftari: {n} ta savol. Hozir oxirgi {len(ids)} tasini qayta yechamiz. "
                   "To'g'ri topgan savol daftardan o'chadi.")
    await begin_quiz(m, state, 0, only=ids)


# ---------- Tushunmadim ----------
async def ai_call(prompt, max_tokens=2500):
    import aiohttp
    body = {"model": AI_MODEL, "max_tokens": max_tokens, "messages": [{"role": "user", "content": prompt}]}
    hdr = {"x-api-key": API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120)) as ses:
        async with ses.post("https://api.anthropic.com/v1/messages", json=body, headers=hdr) as r:
            data = await r.json()
    if r.status != 200:
        raise RuntimeError(str(data)[:200])
    return data["content"][0]["text"]


def charge(uid, amount):
    return bool(run("UPDATE users SET bal=bal-? WHERE id=? AND bal>=?", amount, uid, amount).rowcount)


def refund(uid, amount):
    run("UPDATE users SET bal=bal+? WHERE id=?", amount, uid)


@router.callback_query(F.data.startswith("ex:"))
async def explain_lesson(c: CallbackQuery):
    lid = int(c.data.split(":")[1])
    lesson = get_lesson(lid)
    uid = c.from_user.id
    if not lesson or not API_KEY:
        await c.answer("Hozir ishlamaydi.", show_alert=True)
        return
    user = save_user(c.from_user)
    if not is_open(uid, lid):
        await c.answer("Avval darsni oching.", show_alert=True)
        return
    key = ("ex", uid)
    if key in BUSY:
        await c.answer("Kuting, tayyorlanmoqda...")
        return
    cached = one("SELECT body FROM explain WHERE lesson_id=?", lid)
    await c.answer()
    BUSY.add(key)
    try:
        if cached:
            text = cached["body"]
        else:
            wait = await c.message.answer("⏳ Soddaroq qilib tushuntirilmoqda...")
            text = (await ai_call(
                SIZ + f"Fan: {lesson['subject']}. Auditoriya: {LEVEL_DESC[lesson['level']]}.\nQuyidagi dars matnini o'quvchi tushunmadi. "
                "Uni o'zbek tilida (lotin yozuvi) ancha SODDA qilib, qadam-baqadam, boshqa hayotiy misol bilan qayta tushuntir. "
                "Oxirida 2 qatorli xulosa yoz. Markdown belgilari (*, #) ishlatma. 1200 belgidan oshmasin.\n\n"
                f"Mavzu: {lesson['title']}\n{lesson['body']}", 1200)).strip()[:3500]
            run("INSERT OR REPLACE INTO explain VALUES(?,?)", lid, text)
            try:
                await wait.delete()
            except TelegramAPIError:
                pass
        await c.message.answer("🤔 <b>Soddaroq tushuntirish</b>\n\n" + md_clean(text)[:3900])
    except Exception as exc:  # noqa: BLE001
        logging.warning("Tushuntirish xatosi: %s", exc)
        await c.message.answer("❌ Tayyorlab bo'lmadi. Birozdan so'ng qayta urinib ko'ring.")
    finally:
        BUSY.discard(key)


# ---------- Mavzu buyurtma ----------
class Order(StatesGroup):
    topic = State()


@router.message(F.text == "✍️ Mavzu buyurtma")
async def order_start(m: Message, state: FSMContext):
    await state.clear()
    user = save_user(m.from_user)
    if not user["level"] and m.from_user.id != ADMIN_ID:
        await m.answer(GRADE_ASK, reply_markup=grade_kb())
        return
    if not API_KEY:
        await m.answer("Bu xizmat hozir ishlamaydi.")
        return
    await m.answer(f"✍️ Kerakli mavzu bo'yicha dars va test tuzib beramiz.\nNarxi: <b>{ORDER_PRICE} so'm</b>. "
                   f"Balansingiz: {user['bal']} so'm.\n\nQaysi fandan?",
                   reply_markup=ikb(*[[(s["name"], f"ord:{s['id']}")] for s in rows("SELECT * FROM subjects WHERE COALESCE(kind,'maktab')!='til' ORDER BY id")]))


@router.callback_query(F.data.startswith("ord:"))
async def order_subject(c: CallbackQuery, state: FSMContext):
    user = save_user(c.from_user)
    if user["bal"] < ORDER_PRICE and c.from_user.id != ADMIN_ID:
        await c.answer()
        await c.message.answer(f"Balans yetarli emas ({user['bal']} so'm). Kerak: {ORDER_PRICE} so'm.",
                               reply_markup=ikb([("💳 Balansni to'ldirish", "bal")]))
        return
    await state.set_state(Order.topic)
    await state.set_data({"sid": int(c.data.split(":")[1])})
    await c.answer()
    await c.message.answer("Mavzuni yozing (masalan: <i>Kasrlarni qo'shish</i>). Bekor qilish: «📚 Fanlar».")


@router.message(Order.topic, F.text, ~F.text.startswith("/"), ~F.text.in_(MENU_TEXTS))
async def order_make(m: Message, state: FSMContext):
    uid = m.from_user.id
    topic = " ".join(m.text.split())[:80]
    if len(topic) < 3:
        await m.answer("Mavzuni to'liqroq yozing.")
        return
    sid = (await state.get_data()).get("sid")
    sub = one("SELECT name FROM subjects WHERE id=?", sid)
    user = save_user(m.from_user)
    if not sub:
        await state.clear()
        return
    same = one("SELECT id FROM lessons WHERE subject_id=? AND level=? AND lower(title)=lower(?)", sid, user["level"], topic)
    if same:
        await state.clear()
        await m.answer("Bu mavzu allaqachon bor 👇", reply_markup=ikb([("📖 Ochish", f"les:{same['id']}")]))
        return
    key = ("ord", uid)
    if key in BUSY:
        await m.answer("Oldingi buyurtma tayyorlanmoqda, kuting.")
        return
    paid = uid != ADMIN_ID
    if paid and not charge(uid, ORDER_PRICE):
        await state.clear()
        await m.answer("Balans yetarli emas.", reply_markup=ikb([("💳 Balansni to'ldirish", "bal")]))
        return
    await state.clear()
    BUSY.add(key)
    wait = await m.answer("⏳ Dars tuzilmoqda (1 daqiqagacha)...")
    try:
        res = None
        for _ in range(2):
            try:
                res = await make_lesson(sub["name"], user["level"] or 2, topic)
                break
            except (ValueError, KeyError, IndexError, TypeError, json.JSONDecodeError):
                continue
        if not res:
            raise ValueError("chiqmadi")
        lid = save_lesson(sid, user["level"] or 2, topic, *res)
        unlock(uid, lid, ORDER_PRICE if paid else 0)
        try:
            await wait.delete()
        except TelegramAPIError:
            pass
        text, kb = lesson_view(await ensure_video(get_lesson(lid)))
        await m.answer(text, reply_markup=kb)
    except Exception as exc:  # noqa: BLE001
        logging.warning("Buyurtma xatosi: %s", exc)
        if paid:
            refund(uid, ORDER_PRICE)
        await m.answer("❌ Dars tuzilmadi, pul balansga qaytarildi. Mavzuni boshqacha yozib ko'ring.")
    finally:
        BUSY.discard(key)


# ---------- Sertifikat ----------
async def offer_cert(c: CallbackQuery, lesson_id):
    ls = get_lesson(lesson_id)
    if not ls:
        return
    tot = one("SELECT COUNT(*) n FROM lessons WHERE subject_id=? AND level=?", ls["subject_id"], ls["level"])["n"]
    got = one("SELECT COUNT(*) n FROM done d JOIN lessons l ON l.id=d.lesson_id "
              "WHERE d.user_id=? AND l.subject_id=? AND l.level=?", c.from_user.id, ls["subject_id"], ls["level"])["n"]
    if tot >= CERT_MIN and got >= tot:
        await c.message.answer(f"🎓 Tabriklaymiz! <b>{escape(ls['subject'])}</b> ({LEVELS[ls['level']]}) fanining barcha darslarini tugatdingiz.",
                               reply_markup=ikb([("🎓 Sertifikatni olish", f"cert:{ls['subject_id']}:{ls['level']}")]))


def make_cert(name, subject, level):
    from PIL import Image, ImageDraw, ImageFont
    import io
    W, H = 1600, 1130
    im = Image.new("RGB", (W, H), "#fffdf7")
    dr = ImageDraw.Draw(im)
    dr.rectangle((30, 30, W - 30, H - 30), outline="#1f3a6e", width=10)
    dr.rectangle((55, 55, W - 55, H - 55), outline="#c9a227", width=3)
    fb = lambda sz: ImageFont.truetype(str(BASE / "fonts" / "DejaVuSerif-Bold.ttf"), sz)
    fr = lambda sz: ImageFont.truetype(str(BASE / "fonts" / "DejaVuSans.ttf"), sz)

    def center(y, text, font, fill="#1f3a6e"):
        w = dr.textlength(text, font=font)
        while w > W - 200 and font.size > 24:
            font = font.font_variant(size=font.size - 4)
            w = dr.textlength(text, font=font)
        dr.text(((W - w) / 2, y), text, font=font, fill=fill)

    center(150, "SERTIFIKAT", fb(96), "#c9a227")
    center(300, "Quyidagi o'quvchi", fr(38), "#444444")
    center(380, name, fb(80))
    center(520, "fan bo'yicha barcha darslar va testlarni muvaffaqiyatli tugatdi:", fr(38), "#444444")
    center(610, f"{subject}", fb(70))
    center(710, f"({LEVELS[level]})", fr(40), "#444444")
    center(930, datetime.now(TZ).strftime("%d.%m.%Y"), fr(36), "#444444")
    center(985, "To'garak boti", fb(36))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


@router.callback_query(F.data.startswith("cert:"))
async def send_cert(c: CallbackQuery):
    from aiogram.types import BufferedInputFile
    _, sid, level = c.data.split(":")
    sid, level = int(sid), int(level)
    tot = one("SELECT COUNT(*) n FROM lessons WHERE subject_id=? AND level=?", sid, level)["n"]
    got = one("SELECT COUNT(*) n FROM done d JOIN lessons l ON l.id=d.lesson_id "
              "WHERE d.user_id=? AND l.subject_id=? AND l.level=?", c.from_user.id, sid, level)["n"]
    sub = one("SELECT name FROM subjects WHERE id=?", sid)
    if not sub or tot < CERT_MIN or got < tot:
        await c.answer("Sertifikat uchun fandagi barcha darslarni tugating.", show_alert=True)
        return
    await c.answer()
    png = make_cert(c.from_user.full_name[:40], sub["name"], level)
    await c.message.answer_document(BufferedInputFile(png, filename="sertifikat.png"),
                                    caption="🎓 Sertifikatingiz. Do'stlaringizga ko'rsating!")


# ---------- Qiyin vazifa (bot tekshiradi) ----------
class Hw(StatesGroup):
    ans = State()


HW_POINTS = 20


def _num(x):
    from fractions import Fraction
    try:
        return float(Fraction(x))
    except (ValueError, ZeroDivisionError):
        return None


def _norm_ans(t):
    t = (t or "").strip().lower().replace(",", ".").replace("−", "-").replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", "", t).strip(".;!")


def check_answer(user_text, key):
    import re as _re
    u = _norm_ans(user_text)
    for k in str(key).split("|"):
        k = _norm_ans(k)
        if not k:
            continue
        if u == k:
            return True
        kn = _num(k)
        if kn is not None:
            m = _re.match(r"-?\d+(?:\.\d+)?(?:/\d+)?", u)
            if m and _re.fullmatch(r"[a-zа-яё%°²³/]*", u[m.end():]):
                un = _num(m.group(0))
                if un is not None and abs(un - kn) <= 1e-6 * max(1.0, abs(kn)):
                    return True
    return False


async def hw_ask(m: Message, state: FSMContext):
    d = await state.get_data()
    t = one("SELECT * FROM tasks WHERE id=?", d["ids"][d["pos"]])
    await m.answer(f"🧩 <b>Vazifa {d['pos'] + 1}/{len(d['ids'])}</b>\n\n{escape(t['q'])}\n\n"
                   "Javobni yozing (faqat son yoki bitta so'z; masalan: <code>12</code> yoki <code>-3.5</code>).")


@router.callback_query(F.data.startswith("hw:"))
async def hw_start(c: CallbackQuery, state: FSMContext):
    lid = int(c.data.split(":")[1])
    uid = c.from_user.id
    if not (uid == ADMIN_ID or is_open(uid, lid)):
        await c.answer("Avval darsni oching.", show_alert=True)
        return
    ids = [r["id"] for r in rows("SELECT id FROM tasks WHERE lesson_id=? ORDER BY id", lid)]
    if not ids:
        await c.answer("Bu darsda vazifa yo'q.", show_alert=True)
        return
    await c.answer()
    await state.set_state(Hw.ans)
    await state.set_data({"ids": ids, "pos": 0, "score": 0, "lid": lid})
    await hw_ask(c.message, state)


@router.message(Hw.ans, F.text, ~F.text.in_(MENU_TEXTS), ~F.text.startswith("/"))
async def hw_answer(m: Message, state: FSMContext):
    d = await state.get_data()
    if not d or d["pos"] >= len(d["ids"]):
        await state.clear()
        return
    t = one("SELECT * FROM tasks WHERE id=?", d["ids"][d["pos"]])
    right = check_answer(m.text, t["a"])
    if right:
        got = run("INSERT OR IGNORE INTO points VALUES(?,?,?,?,?)", m.from_user.id, -t["id"], HW_POINTS,
                  int(time.time()), week_start()).rowcount
        d["score"] += 1
        res = "✅ <b>To'g'ri!</b>" + (f" +{HW_POINTS} ball" if got else "")
    else:
        res = f"❌ <b>Noto'g'ri.</b> To'g'ri javob: <b>{escape(t['a'])}</b>"
    sol = f"\n\n💡 <b>Yechim:</b> {escape(t['sol'])}" if t["sol"] else ""
    await m.answer(res + sol)
    d["pos"] += 1
    await state.set_data(d)
    if d["pos"] < len(d["ids"]):
        await hw_ask(m, state)
        return
    await state.clear()
    n = len(d["ids"])
    await m.answer(f"🧩 Vazifa tugadi: <b>{d['score']}/{n}</b>\n" +
                   ("🏅 Zo'r natija!" if d["score"] == n else "Xato qilgan masalalar yechimini qayta o'qib chiqing, keyin yana urinib ko'ring."),
                   reply_markup=menu(m.from_user.id))


# ---------- Ustoz (savol-javob) ----------
class Tutor(StatesGroup):
    chat = State()


SIZ = ("Foydalanuvchiga HAR DOIM hurmat bilan «siz» deb murojaat qil (hech qachon «sen», «sening», «senga» dema); "
       "o'zbekcha javoblaringda «siz»ning hurmatli shaklidan foydalan. ")
TUTOR_SYS = (SIZ + "Sen «Ustoz» — maktab o'quvchilari va abituriyentlar uchun o'quv yordamchisan. O'quvchi darajasi: {lvl}. "
             "Faqat o'quv fanlari (matematika, fizika, kimyo, biologiya, ona tili, chet tillari, tarix, geografiya, informatika) bo'yicha savollarga javob ber; "
             "boshqa mavzularda muloyimlik bilan rad et va o'quv savoli so'rashni taklif qil. "
             "O'quvchi qaysi tilda yozsa, shu tilda javob ber (asosan o'zbek lotin). Masalani faqat javob bilan emas, qadam-baqadam tushuntir. "
             "Aniq bilmasangiz, taxmin qilma — shuni ayt. Javob 900 belgidan oshmasin. "
             "Markdown belgilari (*, #, `) ishlatma; formulalarni oddiy matnda yoz (x², √, ×, ÷). Rasmda masala bo'lsa, avval uni o'qib, keyin yech.")


async def ai_chat(system, messages, max_tokens=900):
    import aiohttp
    body = {"model": AI_MODEL, "max_tokens": max_tokens, "system": system, "messages": messages}
    hdr = {"x-api-key": API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=90)) as ses:
        async with ses.post("https://api.anthropic.com/v1/messages", json=body, headers=hdr) as r:
            data = await r.json()
    if r.status != 200:
        raise RuntimeError(str(data)[:200])
    return data["content"][0]["text"]


def tutor_today(uid):
    day = datetime.now(TZ).date().isoformat()
    r = one("SELECT n FROM tutor_use WHERE user_id=? AND day=?", uid, day)
    return day, (r["n"] if r else 0)


@router.message(F.text == "🧑‍🏫 Ustoz")
async def tutor_start(m: Message, state: FSMContext):
    await state.clear()
    user = save_user(m.from_user)
    if not API_KEY:
        await m.answer("Bu xizmat hozir ishlamaydi.")
        return
    await state.set_state(Tutor.chat)
    await state.set_data({"h": []})
    left = "cheksiz" if m.from_user.id == ADMIN_ID else f"{user['tq'] or 0} ta"
    await m.answer("🧑‍🏫 <b>Ustoz</b> savollaringizga javob beradi: masala, qoida yoki tushunmagan mavzu.\n\n"
                   "Savolni yozing yoki <b>masala rasmini</b> yuboring.\n"
                   f"Qolgan savollar: <b>{left}</b>. Paket: {TUTOR_PACK} ta savol — <b>{TUTOR_PRICE} so'm</b>.\n"
                   "Chiqish uchun pastdagi istalgan tugmani bosing.",
                   reply_markup=None if (user["tq"] or m.from_user.id == ADMIN_ID) else
                   ikb([(f"✅ {TUTOR_PACK} savol — {TUTOR_PRICE} so'm", "tbuy")]))


@router.callback_query(F.data == "tbuy")
async def tutor_buy(c: CallbackQuery):
    user = save_user(c.from_user)
    if not charge(c.from_user.id, TUTOR_PRICE):
        await c.answer()
        await c.message.answer(f"Balans yetarli emas ({user['bal']} so'm). Kerak: {TUTOR_PRICE} so'm.",
                               reply_markup=ikb([("💳 Balansni to'ldirish", "bal")]))
        return
    run("UPDATE users SET tq=COALESCE(tq,0)+? WHERE id=?", TUTOR_PACK, c.from_user.id)
    await c.answer("Paket olindi ✅")
    await c.message.answer(f"✅ Sizda {TUTOR_PACK} ta savol bor. Savolingizni yozing yoki rasm yuboring.")


# ---------- Suhbat mashqi (Ingliz va Rus tillari) ----------
SCEN = {
 "en": ("Ingliz tili", "English", [
   ("Restoranda", "waiter in a restaurant", "Hello! Welcome to our restaurant. What would you like to order?", "Salom! Restoranimizga xush kelibsiz. Nima buyurtma qilasiz?"),
   ("Do'konda", "shop assistant in a clothes shop", "Good afternoon! Can I help you find something?", "Xayrli kun! Biror narsa topishga yordam beraymi?"),
   ("Aeroportda", "airport check-in officer", "Good morning. May I see your passport and ticket, please?", "Xayrli tong. Pasport va chiptangizni ko'rsatsangiz."),
   ("Mehmonxonada", "hotel receptionist", "Welcome to our hotel. Do you have a reservation?", "Mehmonxonamizga xush kelibsiz. Bron qilganmisiz?"),
   ("Tanishuv", "a friendly new classmate", "Hi! I'm Sam. I'm new here. What's your name?", "Salom! Men Semman. Bu yerda yangiman. Ismingiz nima?"),
   ("Ish suhbati", "HR interviewer", "Good morning. Please, tell me a little about yourself.", "Xayrli tong. O'zingiz haqingizda qisqacha gapirib bering.")]),
 "ru": ("Rus tili", "русский", [
   ("Restoranda", "официант в ресторане", "Здравствуйте! Добро пожаловать. Что будете заказывать?", "Assalomu alaykum! Xush kelibsiz. Nima buyurtma qilasiz?"),
   ("Do'konda", "продавец в магазине", "Добрый день! Вам что-нибудь подсказать?", "Xayrli kun! Biror narsani maslahat beraymi?"),
   ("Aeroportda", "сотрудник регистрации в аэропорту", "Доброе утро. Ваш паспорт и билет, пожалуйста.", "Xayrli tong. Pasport va chiptangizni bering."),
   ("Mehmonxonada", "администратор гостиницы", "Добро пожаловать в наш отель. Вы бронировали номер?", "Mehmonxonamizga xush kelibsiz. Xona bron qilganmisiz?"),
   ("Tanishuv", "новый одноклассник", "Привет! Меня зовут Саша. А тебя как зовут?", "Salom! Mening ismim Sasha. Sizning ismingiz nima?"),
   ("Ish suhbati", "менеджер по персоналу", "Здравствуйте. Расскажите, пожалуйста, немного о себе.", "Assalomu alaykum. O'zingiz haqingizda qisqacha gapirib bering.")]),
}


@router.message(F.text == "🗣 Suhbat")
async def talk_start(m: Message, state: FSMContext):
    await state.clear()
    save_user(m.from_user)
    if not API_KEY:
        await m.answer("Bu xizmat hozir ishlamaydi.")
        return
    await m.answer("🗣 <b>Suhbat mashqi</b>: tilni jonli gaplashib o'rganing. Men rolga kirib suhbatlashaman, xatolaringizni tuzataman, "
                   f"o'zbekcha tarjimasini beraman. Har javob 1 ta Ustoz savoli hisobidan ({TUTOR_PACK} ta = {TUTOR_PRICE} so'm).\n\nQaysi til?",
                   reply_markup=ikb([("🇬🇧 Ingliz tili", "cv:en"), ("🇷🇺 Rus tili", "cv:ru")]))


@router.callback_query(F.data.startswith("cv:"))
async def talk_lang(c: CallbackQuery):
    lang = c.data.split(":")[1]
    await c.answer()
    await c.message.answer("Vaziyatni tanlang:", reply_markup=ikb(
        *[[(sc[0], f"cs:{lang}:{i}")] for i, sc in enumerate(SCEN[lang][2])]))


@router.callback_query(F.data.startswith("cs:"))
async def talk_scene(c: CallbackQuery, state: FSMContext):
    _, lang, i = c.data.split(":")
    name, lname, scenes = SCEN[lang]
    title, role, opener, tr = scenes[int(i)]
    user = save_user(c.from_user)
    sysmsg = (SIZ + f"Sen {lname} tili bo'yicha suhbat sherigisan. Vaziyat: «{title}». Sening rolling: {role}. "
              f"Suhbatni sen boshlagansan, birinchi gapingiz: «{opener}». O'quvchi o'zbek, tilni endi o'rganmoqda: oddiy, qisqa gaplar ishlat. "
              "Har javobing aynan shu tuzilishda bo'lsin: 1) rolingdagi qisqa javob (1-2 gap) o'sha tilda; 2) keyingi qatorda '🇺🇿' belgisi bilan o'zbekcha tarjimasi; "
              "3) agar o'quvchi xato yozgan bo'lsa, yangi qatorda '✏️ Tuzatish:' bilan to'g'ri variantni va 1 gaplik izohni o'zbekcha yoz (xato bo'lmasa bu qatorni yozma). "
              "O'quvchi o'zbekcha yozsa ham rolingdan chiqma: o'sha rolda {lname} tilida javob ber va 🇺🇿 tarjimasini qo'sh. "
              "Rolingdan chiqma, mavzudan chetga o'tma. Markdown belgilari ishlatma.")
    await state.set_state(Tutor.chat)
    await state.set_data({"h": [], "sys": sysmsg})
    await c.answer()
    left = "cheksiz" if c.from_user.id == ADMIN_ID else f"{user['tq'] or 0} ta"
    await c.message.answer(f"🗣 <b>{title}</b> ({lname}). Qolgan savollar: {left}.\nBoshladik:\n\n{escape(opener)}\n🇺🇿 <i>{escape(tr)}</i>\n\n"
                           "Javobingizni shu tilda yozing. Chiqish: pastdagi istalgan tugma.")


@router.message(Tutor.chat, (F.text & ~F.text.in_(MENU_TEXTS) & ~F.text.startswith("/")) | F.photo)
async def tutor_ask(m: Message, state: FSMContext):
    import base64
    uid = m.from_user.id
    key = ("tu", uid)
    if key in BUSY:
        await m.answer("Oldingi savolga javob tayyorlanmoqda, kuting.")
        return
    q = (m.text or m.caption or "").strip()[:1500]
    if not q and not m.photo:
        return
    user = save_user(m.from_user)
    paid = uid != ADMIN_ID
    if paid and (user["tq"] or 0) <= 0:
        await m.answer(f"Savollaringiz tugadi. Yangi paket: {TUTOR_PACK} ta savol — <b>{TUTOR_PRICE} so'm</b>.",
                       reply_markup=ikb([(f"✅ {TUTOR_PACK} savol — {TUTOR_PRICE} so'm", "tbuy")]))
        return
    BUSY.add(key)
    try:
        content = []
        if m.photo:
            buf = await m.bot.download(m.photo[-1])
            content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                        "data": base64.b64encode(buf.read()).decode()}})
        content.append({"type": "text", "text": q or "Rasmdagi masalani yechib bering."})
        h = (await state.get_data()).get("h", [])[-6:]
        msgs = h + [{"role": "user", "content": content}]
        await m.bot.send_chat_action(m.chat.id, "typing")
        sysmsg = (await state.get_data()).get("sys") or TUTOR_SYS.format(lvl=grade_label(user) if user["level"] else "maktab")
        ans = (await ai_chat(sysmsg, msgs)).strip()[:3500]
        if paid:
            run("UPDATE users SET tq=MAX(0,COALESCE(tq,0)-1) WHERE id=?", uid)
        h += [{"role": "user", "content": q or "(rasm)"}, {"role": "assistant", "content": ans}]
        await state.update_data(h=h[-8:])
        await m.answer(md_clean(ans)[:4000])
    except Exception as exc:  # noqa: BLE001
        logging.warning("Ustoz xatosi: %s", exc)
        await m.answer("❌ Javob tayyorlanmadi (savolingiz hisobdan yechilmadi). Birozdan so'ng qayta yuboring.")
    finally:
        BUSY.discard(key)


# ---------- Balans va to'lov ----------
class Pay(StatesGroup):
    check = State()


def bal_text(uid):
    u = one("SELECT bal FROM users WHERE id=?", uid)
    card = (f"Karta: <code>{escape(CARD)}</code>\n{escape(CARD_OWNER)}\n\n" if CARD else
            "To'lov kartasi hali sozlanmagan.\n\n")
    return (f"💳 <b>Balans: {u['bal']} so'm</b>\nDars narxi: boshlang'ich {PRICES[1]}, o'rta maxsus {PRICES[2]}, "
            f"abituriyent {PRICES[3]} so'm. Dars narxiga test va vazifalar kiradi, ochilgan darsni qayta ko'rish bepul.\n\n{card}"
            "To'ldirish uchun summani tanlang, kartaga o'tkazing va chek rasmini yuboring.")


def bal_kb():
    rows_ = [[(f"{a} so'm", f"pay:{a}") for a in TOPUPS[:2]], [(f"{a} so'm", f"pay:{a}") for a in TOPUPS[2:4]],
             [(f"{TOPUPS[4]} so'm", f"pay:{TOPUPS[4]}")]]
    return ikb(*rows_)


@router.message(F.text == "💳 Balans")
async def balance(m: Message, state: FSMContext):
    await state.clear()
    save_user(m.from_user)
    await m.answer(bal_text(m.from_user.id), reply_markup=bal_kb())


@router.callback_query(F.data == "bal")
async def balance_cb(c: CallbackQuery, state: FSMContext):
    await state.clear()
    save_user(c.from_user)
    await c.answer()
    await c.message.answer(bal_text(c.from_user.id), reply_markup=bal_kb())


@router.callback_query(F.data.startswith("pay:"))
async def pay_start(c: CallbackQuery, state: FSMContext):
    amount = int(c.data.split(":")[1])
    if amount not in TOPUPS or not CARD:
        await c.answer("Hozir to'lov qabul qilinmaydi.", show_alert=True)
        return
    save_user(c.from_user)
    old = one("SELECT id FROM pays WHERE user_id=? AND status='check'", c.from_user.id)
    if old:
        await c.answer("Oldingi chekingiz tekshirilmoqda. Biroz kuting.", show_alert=True)
        return
    run("UPDATE pays SET status='cancel' WHERE user_id=? AND status='wait'", c.from_user.id)
    pid = run("INSERT INTO pays(user_id,amount,status,ts) VALUES(?,?,?,?)",
              c.from_user.id, amount, "wait", int(time.time())).lastrowid
    await state.set_state(Pay.check)
    await state.set_data({"pid": pid})
    await c.answer()
    await c.message.answer(f"<b>{amount} so'm</b> ni shu kartaga o'tkazing:\n<code>{escape(CARD)}</code>\n"
                           f"{escape(CARD_OWNER)}\n\nKeyin <b>chek rasmini</b> (skrinshot) shu yerga yuboring.\n"
                           "Bekor qilish: «📚 Fanlar» tugmasi.")


@router.message(Pay.check, F.photo | F.document)
async def pay_check(m: Message, state: FSMContext):
    pid = (await state.get_data()).get("pid")
    p = one("SELECT * FROM pays WHERE id=? AND user_id=? AND status='wait'", pid, m.from_user.id)
    if not p:
        await state.clear()
        await m.answer("To'lov so'rovi topilmadi. «💳 Balans» orqali qayta boshlang.", reply_markup=menu(m.from_user.id))
        return
    run("UPDATE pays SET status='check' WHERE id=?", pid)
    await state.clear()
    await m.answer("Chek qabul qilindi ✅ Tasdiqlangach, balansingizga tushadi va sizga xabar keladi.", reply_markup=menu(m.from_user.id))
    if ADMIN_ID:
        try:
            await m.bot.send_message(ADMIN_ID, f"💳 To'lov: <b>{p['amount']} so'm</b>\n"
                                     f"{escape(m.from_user.full_name)} (<code>{m.from_user.id}</code>)")
            await m.copy_to(ADMIN_ID, reply_markup=ikb([("✅ Tasdiqlash", f"adm:pk:{pid}"),
                                                         ("❌ Rad etish", f"adm:pr:{pid}")]))
        except TelegramAPIError:
            logging.warning("Chek adminga yuborilmadi")


# ---------- Reyting va profil ----------
@router.message(F.text == "🏆 Reyting")
async def rating(m: Message, state: FSMContext):
    await state.clear()
    save_user(m.from_user)
    top = rows("SELECT u.id, u.name, SUM(p.pts) s FROM points p JOIN users u "
               "ON u.id=p.user_id WHERE p.ts>=? GROUP BY u.id ORDER BY s DESC, "
               "MAX(p.ts) LIMIT 10", week_start())
    if not top:
        await m.answer("Bu hafta hali hech kim ball olmadi. Birinchi bo'ling!")
        return
    medals = ["🥇", "🥈", "🥉"]
    await m.answer("<b>Hafta reytingi</b>\n\n" + "\n".join(
        f"{medals[i] if i < 3 else f'{i + 1}.'} {escape(u['name'])}: {u['s']} ball"
        + (" (siz)" if u["id"] == m.from_user.id else "") for i, u in enumerate(top)))


def profile_view(uid):
    u = one("SELECT * FROM users WHERE id=?", uid)
    pts = one("SELECT COALESCE(SUM(pts),0) s FROM points WHERE user_id=?", uid)["s"]
    n = one("SELECT COUNT(*) n FROM done WHERE user_id=?", uid)["n"]
    text = (f"👤 <b>{escape(u['name'])}</b>\nSinf: {grade_label(u)}\n"
            f"Tugatilgan darslar: {n}\nJami ball: {pts}\nBalans: {u['bal']} so'm\n"
            f"🔥 Ketma-ket kunlar: {u['streak'] or 0}\n"
            f"Kunlik dars: {'yoqilgan' if u['daily'] else 'o‘chirilgan'}")
    return text, ikb([("🔄 Sinfni o'zgartirish", "chlvl")],
                     [("🔕 Kunlik darsni o'chirish" if u["daily"]
                       else "🔔 Kunlik darsni yoqish", "daily")])


@router.message(F.text == "👤 Profil")
async def profile(m: Message, state: FSMContext):
    await state.clear()
    save_user(m.from_user)
    text, kb = profile_view(m.from_user.id)
    await m.answer(text, reply_markup=kb)


@router.callback_query(F.data == "chlvl")
async def change_level(c: CallbackQuery):
    await c.answer()
    await c.message.answer(GRADE_ASK, reply_markup=grade_kb())


@router.callback_query(F.data == "daily")
async def toggle_daily(c: CallbackQuery):
    save_user(c.from_user)
    run("UPDATE users SET daily=1-daily WHERE id=?", c.from_user.id)
    await c.answer("Saqlandi")
    text, kb = profile_view(c.from_user.id)
    await c.message.edit_text(text, reply_markup=kb)


@router.message(Pay.check)
async def pay_wait_photo(m: Message):
    await m.answer("Chek rasmini (skrinshot) yuboring. Bekor qilish: «📚 Fanlar».")


# ---------- Admin ----------
class Adm(StatesGroup):
    video = State()
    subject = State()
    title = State()
    body = State()
    question = State()


admin = Router()
admin.message.filter(F.from_user.id == ADMIN_ID)
admin.callback_query.filter(F.from_user.id == ADMIN_ID)

Q_HELP = ("Savolni shu ko'rinishda yuboring:\n\n"
          "<code>O'zbekiston poytaxti qaysi shahar?\n+Toshkent\n-Samarqand\n-Buxoro\n"
          "!Toshkent 1930-yildan beri poytaxt</code>\n\n"
          "+ to'g'ri javob (bitta), - xato javob, ! izoh (shart emas).")
FINISH = ikb([("✅ Tugatish", "adm:end")])


def parse_question(text):
    question, good, bad, note = [], [], [], ""
    for line in (x.strip() for x in text.splitlines()):
        if not line:
            continue
        if line[0] == "+":
            good.append(line[1:].strip())
        elif line[0] == "-" and (good or bad or question):
            bad.append(line[1:].strip())
        elif line[0] == "!":
            note = line[1:].strip()
        else:
            question.append(line)
    if not question or len(good) != 1 or not 1 <= len(bad) <= 5 or not all(good + bad):
        return None
    return "\n".join(question), good + bad, note


@admin.message(F.text == "⚙️ Admin")
@admin.message(Command("admin"))
async def adm_menu(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("⚙️ Admin panel", reply_markup=ikb(
        [("➕ Fan", "adm:sub"), ("➕ Dars", "adm:les")],
        [("📚 Reja bo'yicha darslar", "adm:plan")],
        [("🎬 Video qo'shish", "adm:pick:v")],
        [("🤖 Avto dars", "adm:auto")],
        [("➕ Savol", "adm:pick:q"), ("🗑 Darsni o'chirish", "adm:pick:x")],
        [("📊 Statistika", "adm:stat")]))


@admin.callback_query(F.data == "adm:stat")
async def adm_stat(c: CallbackQuery):
    await c.answer()
    n = [one(f"SELECT COUNT(*) n FROM {t}")["n"] for t in ("users", "lessons", "questions")]
    week = one("SELECT COUNT(DISTINCT user_id) n FROM points WHERE ts>=?", week_start())["n"]
    inc = one("SELECT COALESCE(SUM(amount),0) s FROM pays WHERE status='ok'")["s"]
    paid = one("SELECT COUNT(DISTINCT user_id) n FROM pays WHERE status='ok'")["n"]
    wait = one("SELECT COUNT(*) n FROM pays WHERE status='check'")["n"]
    await c.message.answer(f"📊 Foydalanuvchilar: {n[0]}\nBu hafta ball olganlar: {week}\n"
                           f"Darslar: {n[1]}\nSavollar: {n[2]}\n\n"
                           f"💰 Tushum: {inc} so'm ({paid} ta to'lovchi)\nTasdiq kutayotgan chek: {wait}")


@admin.callback_query(F.data == "adm:sub")
async def adm_sub(c: CallbackQuery, state: FSMContext):
    await c.answer()
    await state.set_state(Adm.subject)
    await c.message.answer("Yangi fan nomini yozing:")


@admin.message(Adm.subject, F.text, ~F.text.startswith("/"))
async def adm_sub_save(m: Message, state: FSMContext):
    added = run("INSERT OR IGNORE INTO subjects(name) VALUES(?)", m.text.strip()[:40]).rowcount
    await state.clear()
    await m.answer("Fan qo'shildi ✅" if added else "Bunday fan bor.")


@admin.callback_query(F.data == "adm:les")
async def adm_les(c: CallbackQuery):
    await c.answer()
    await c.message.answer("Qaysi fanga?", reply_markup=ikb(
        *[[(s["name"], f"adm:ls:{s['id']}")] for s in rows("SELECT * FROM subjects ORDER BY id")]))


@admin.callback_query(F.data.startswith("adm:ls:"))
async def adm_les_level(c: CallbackQuery):
    await c.answer()
    await c.message.answer("Qaysi daraja uchun?",
                           reply_markup=levels_kb(f"adm:ll:{c.data.split(':')[2]}"))


@admin.callback_query(F.data.startswith("adm:ll:"))
async def adm_les_title(c: CallbackQuery, state: FSMContext):
    await c.answer()
    _, _, sid, level = c.data.split(":")
    await state.set_state(Adm.title)
    await state.set_data({"sid": int(sid), "level": int(level)})
    await c.message.answer("Mavzu nomini yozing:")


@admin.message(Adm.title, F.text, ~F.text.startswith("/"))
async def adm_les_body(m: Message, state: FSMContext):
    await state.update_data(title=m.text.strip()[:60])
    await state.set_state(Adm.body)
    await m.answer("Endi dars matnini yuboring (3000 belgigacha):")


@admin.message(Adm.body, F.text, ~F.text.startswith("/"))
async def adm_les_save(m: Message, state: FSMContext):
    if len(m.text) > 3000:
        await m.answer(f"Matn uzun: {len(m.text)} belgi. Qisqartirib qayta yuboring.")
        return
    d = await state.get_data()
    lid = run("INSERT INTO lessons(subject_id,level,title,body) VALUES(?,?,?,?)",
              d["sid"], d["level"], d["title"], m.text).lastrowid
    await state.set_state(Adm.question)
    await state.set_data({"lid": lid})
    await m.answer("Dars saqlandi ✅\n\n" + Q_HELP, reply_markup=FINISH)


@admin.message(Adm.question, F.text, ~F.text.startswith("/"))
async def adm_q_save(m: Message, state: FSMContext):
    parsed = parse_question(m.text)
    if not parsed or len(m.text) > 1500:
        await m.answer("Tushunmadim. " + Q_HELP, reply_markup=FINISH)
        return
    lid = (await state.get_data())["lid"]
    with db:
        add_question(lid, *parsed)
    n = one("SELECT COUNT(*) n FROM questions WHERE lesson_id=?", lid)["n"]
    await m.answer(f"Savol qo'shildi ✅ (jami {n}). Yana yuboring yoki tugating.",
                   reply_markup=FINISH)


@admin.callback_query(F.data.startswith("adm:pk:"))
async def adm_pay_ok(c: CallbackQuery):
    pid = int(c.data.split(":")[2])
    p = one("SELECT * FROM pays WHERE id=?", pid)
    if not p or not run("UPDATE pays SET status='ok' WHERE id=? AND status='check'", pid).rowcount:
        await c.answer("Bu to'lov allaqachon ko'rib chiqilgan.", show_alert=True)
        return
    run("UPDATE users SET bal=bal+? WHERE id=?", p["amount"], p["user_id"])
    await c.answer("Tasdiqlandi")
    await c.message.edit_reply_markup(reply_markup=None)
    await c.message.answer(f"✅ {p['amount']} so'm balansga qo'shildi (ID {p['user_id']}).")
    try:
        await c.bot.send_message(p["user_id"], f"✅ Balansingiz <b>{p['amount']} so'm</b>ga to'ldirildi. "
                                 "Darslarni ochishingiz mumkin.")
    except TelegramAPIError:
        pass


@admin.callback_query(F.data.startswith("adm:pr:"))
async def adm_pay_no(c: CallbackQuery):
    pid = int(c.data.split(":")[2])
    p = one("SELECT * FROM pays WHERE id=?", pid)
    if not p or not run("UPDATE pays SET status='no' WHERE id=? AND status='check'", pid).rowcount:
        await c.answer("Bu to'lov allaqachon ko'rib chiqilgan.", show_alert=True)
        return
    await c.answer("Rad etildi")
    await c.message.edit_reply_markup(reply_markup=None)
    try:
        await c.bot.send_message(p["user_id"], "❌ To'lovingiz tasdiqlanmadi. Chek aniq bo'lsa, qayta urinib ko'ring.")
    except TelegramAPIError:
        pass


@admin.message(Command("bal"))
async def adm_bal(m: Message, command: CommandObject):
    """/bal USER_ID SUMMA — qo'lda balans berish (manfiy bo'lsa ayiradi)."""
    try:
        uid, amount = (int(x) for x in (command.args or "").split())
    except ValueError:
        await m.answer("Format: <code>/bal 123456 5000</code>")
        return
    if not run("UPDATE users SET bal=MAX(0,bal+?) WHERE id=?", amount, uid).rowcount:
        await m.answer("Bunday foydalanuvchi topilmadi.")
        return
    await m.answer("Bajarildi ✅")


# ----- avtomatik dars tuzish
class Auto(StatesGroup):
    topics = State()


LEVEL_DESC = {4: "o'zbek tilida so'zlashuvchi, bu chet tilini noldan o'rganayotgan o'quvchilar va kattalar (A1-A2, juda sodda)",
              1: "boshlang'ich sinf (1-4) o'quvchilari (juda sodda, qisqa gaplar)",
              2: "o'rta maxsus ta'lim (5-11-sinf) o'quvchilari",
              3: "abituriyentlar (OTM kirish imtihoni, DTM): chuqur, aniq va qiyin darajada"}


# ---------- Til o'rganish: lug'at va so'zlashgich ----------
WS_PREFIX = ("Lug'at:", "So'zlashgich:")


async def make_wordset(subject, level, title):
    """Lug'at yoki so'zlashgich to'plami. Savollar kod bilan tuziladi (xatosiz)."""
    kind, topic = [x.strip() for x in title.split(":", 1)]
    lang = LANG_OF.get(subject, "ingliz")
    n = {1: 12, 2: 20, 3: 20, 4: 20}[level] if kind == "Lug'at" else {1: 10, 2: 16, 3: 16, 4: 16}[level]
    lvl = {1: "boshlang'ich (A0-A1)", 2: "A1-B1", 3: "B1-B2, imtihon (IELTS/DTM) darajasi", 4: "noldan (A1-A2)"}[level]
    note = LANG_NOTE.get(lang, "")
    if kind == "Lug'at":
        spec = (f"{n} ta eng foydali so'z. Har biri: \"w\" ({lang} tilida so'z, rus tilida kerak bo'lsa asosiy shaklda), "
                "\"tr\" (o'zbekcha tarjima, 1-3 so'z), \"ts\" (o'zbek lotin harflarida o'qilishi), "
                "\"ex\" (shu so'z qatnashgan qisqa misol gap), \"et\" (misolning o'zbekcha tarjimasi).")
        shape = '{"items":[{"w":"","tr":"","ts":"","ex":"","et":""}],"tip":"qiziqarli eslab qolish yo\'li yoki fakt (1-2 gap)"}'
    else:
        spec = (f"{n} ta eng ko'p kerak bo'ladigan jonli so'zlashuv iborasi (to'liq gap). Har biri: \"w\" ({lang} tilida ibora), "
                "\"tr\" (tabiiy o'zbekcha tarjima), \"ts\" (o'zbek lotin harflarida o'qilishi).")
        shape = '{"items":[{"w":"","tr":"","ts":""}],"tip":"madaniy maslahat yoki odob qoidasi (1-2 gap)"}'
    prompt = (SIZ + f"{lang} tilini o'rganayotgan o'zbek tilida so'zlashuvchi o'quvchi uchun to'plam tuz. Mavzu: {topic}. Daraja: {lvl}.\n{spec} {note}\n"
              "Imlo va tarjima aniq bo'lsin, uydirma so'z yozma. Hamma so'z/iboralar bir-biridan farq qilsin.\n"
              f"Faqat JSON: {shape}")
    txt = await ai_call(prompt, 3500)
    j = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])
    items = []
    for it in j["items"]:
        w, tr = str(it.get("w", "")).strip(), str(it.get("tr", "")).strip()
        if w and tr and len(w) <= 80 and len(tr) <= 80:
            items.append({"w": w, "tr": tr, "ts": str(it.get("ts", "")).strip()[:80],
                          "ex": str(it.get("ex", "")).strip()[:160], "et": str(it.get("et", "")).strip()[:160]})
    if len(items) < 8 or len({i["w"].lower() for i in items}) < len(items) - 1:
        raise ValueError("To'plam to'liq chiqmadi")
    return wordset_build(topic, kind, items, j.get("tip"))


def wordset_build(topic, kind, items, tip):
    head = "🗣 So'zlar" if kind == "Lug'at" else "💬 Iboralar"
    lines = [f"{head}: <b>{escape(topic)}</b>\n"]
    for k, it in enumerate(items, 1):
        ts = f" [{escape(it['ts'])}]" if it["ts"] else ""
        lines.append(f"{k}. <b>{escape(it['w'])}</b>{ts} — {escape(it['tr'])}")
        if it["ex"]:
            lines.append(f"    ▫️ {escape(it['ex'])}" + (f" — <i>{escape(it['et'])}</i>" if it["et"] else ""))
    if tip:
        lines.append(f"\n💡 {escape(str(tip).strip()[:300])}")
    return "\n".join(lines), wordset_questions(items, kind == "Lug'at"), []


def wordset_questions(items, with_cloze):
    """Savol turlari: so'z -> tarjima, tarjima -> so'z, bo'sh joyni to'ldirish. To'g'ri javob birinchi."""
    import random
    qs = []
    order = items[:]
    random.shuffle(order)
    for k, it in enumerate(order[:10]):
        others = [o for o in items if o is not it]
        kind = k % 3 if with_cloze else k % 2
        if kind == 0:
            pool = [o["tr"] for o in others if o["tr"].lower() != it["tr"].lower()]
            text, right = f"«{it['w']}» — o'zbekcha tarjimasi qaysi?", it["tr"]
        elif kind == 1:
            pool = [o["w"] for o in others if o["w"].lower() != it["w"].lower()]
            text, right = f"«{it['tr']}» — qaysi variant to'g'ri tarjima?", it["w"]
        else:
            ex = it["ex"]
            pos = ex.lower().find(it["w"].lower())
            if not ex or pos < 0:
                pool = [o["tr"] for o in others if o["tr"].lower() != it["tr"].lower()]
                text, right = f"«{it['w']}» — o'zbekcha tarjimasi qaysi?", it["tr"]
            else:
                text = "Bo'sh joyni to'ldiring:\n" + ex[:pos] + "_____" + ex[pos + len(it["w"]):]
                if it["et"]:
                    text += f"\n({it['et']})"
                pool = [o["w"] for o in others if o["w"].lower() != it["w"].lower()]
                right = ex[pos:pos + len(it["w"])]
        random.shuffle(pool)
        wrong = []
        for p in pool:
            if p.lower() != right.lower() and p.lower() not in [w.lower() for w in wrong]:
                wrong.append(p)
            if len(wrong) == 3:
                break
        if len(wrong) >= 2:
            qs.append([text[:300], [right] + wrong, f"{it['w']} = {it['tr']}"])
    return qs


SPEC = {4: ("matn 1200-2000 belgi: mavzu tushuntirishi o'zbekcha, har qoida uchun 3-5 misol", 8, 3, 5500), 1: ("matn 600-1100 belgi, juda sodda", 6, 0, 2500),
        2: ("matn 1000-1700 belgi: tushuntirish, 1-2 misol, 'Eslab qoling' bandi", 8, 3, 4500),
        3: ("matn 2000-2800 belgi, CHUQUR: aniq ta'rif va formulalar/qoidalar, 2 ta qadamma-qadam yechilgan namunaviy masala yoki tahlil, "
            "tipik xatolar, DTM/kirish imtihoni savol turlari va maslahatlar", 10, 5, 7000)}


async def make_lesson(subject, level, topic):
    """Dars, savollar va vazifalar tuzadi: (matn, [[savol,[javoblar],izoh]], [(masala, javob, yechim)])."""
    spec, nq, nt, mt = SPEC[level]
    hard = ("Savollar va vazifalar QIYIN, murakkab, bir necha qadamli bo'lsin (oddiy ta'rif so'ramasin). " if level == 3 else "")
    tasks_p = ""
    if nt:
        tasks_p = (f"3) 'vazifa': aynan {nt} ta mustaqil masala. Har biri {{\"s\":masala matni,\"j\":aniq javob,\"y\":qisqa yechim (300 belgigacha)}}. "
                   "'j' FAQAT bitta son yoki bitta qisqa so'z/sana/atama bo'lsin (birliksiz, bir nechta javob va izohsiz), "
                   "shunda bot uni avtomatik tekshira oladi. Har masalani ikki usul bilan yechib, javobi to'g'riligiga ishonch hosil qil. "
                   "Bir nechta to'g'ri javob bo'lishi mumkin bo'lgan, noaniq yoki ochiq savol yozma.\n")
    lang = LANG_OF.get(subject)
    til = ""
    if level == 4:
        til = (f"Bu {lang} tili kursi (noldan, A1-A2). Tushuntirish o'zbekcha; HAR BIR misolni {lang} tilida, yoniga [o'zbekcha o'qilishi] va tarjimasini yoz. "
               f"{LANG_NOTE.get(lang, '')} Vazifa javoblari o'zbek yoki lotin harflarida (tarjima yoki raqam) bo'lsin, chet yozuvida yozishni talab qilma.\n")
    prompt = (SIZ + f"Fan: {subject}. Auditoriya: {LEVEL_DESC[level]}. Mavzu: {topic}.\n" + til +
              "O'zbek tilida (lotin yozuvi) dars tuz. Agar bu chet tili yoki rus tili fani bo'lsa, tushuntirishni o'zbekcha yoz, "
              "misollar va qoidalarni esa o'sha tilda (tarjimasi bilan) keltir. Davlat o'quv dasturiga mos bo'lsin.\n"
              f"1) 'matn': {spec}. Markdown belgilari (*, #) ishlatma; formulalarni oddiy matnda yoz (x², √, ×).\n"
              f"2) 'savollar': aynan {nq} ta test savoli. Har biri [savol, [to'g'ri javob, xato1, xato2, xato3], izoh]. {hard}"
              "To'g'ri javob HAR DOIM birinchi. To'g'ri javob boshqalaridan uzunroq bo'lmasin; xato javoblar ishonarli bo'lsin. "
              "Har savolni o'zing yechib tekshir, bahsli yoki noaniq savol yozma. Uydirma fakt yozma.\n"
              + tasks_p +
              'Faqat JSON: {"matn":"...","savollar":[["savol",["to\'g\'ri","x1","x2","x3"],"izoh"]],"vazifa":[{"s":"...","j":"...","y":"..."}]}')
    txt = await ai_call(prompt, mt)
    j = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])
    matn = str(j["matn"]).strip()[:3300 if level == 3 else 2800]
    qs = []
    for q in j["savollar"]:
        text, opts, note = str(q[0]).strip(), [str(o).strip() for o in q[1]][:4], str(q[2] if len(q) > 2 else "").strip()
        if text and len(opts) >= 3 and all(opts) and len(set(opts)) == len(opts):
            qs.append([text[:300], opts, note[:300]])
    tasks = []
    for t in (j.get("vazifa") or []) if nt else []:
        if isinstance(t, dict) and str(t.get("s", "")).strip() and str(t.get("j", "")).strip() and len(str(t["j"])) <= 40:
            tasks.append((str(t["s"]).strip()[:600], str(t["j"]).strip(), str(t.get("y", "")).strip()[:400]))
    if len(matn) < 200 or len(qs) < min(4, nq) or (nt and len(tasks) < 3):
        raise ValueError("Dars to'liq chiqmadi")
    return matn, qs, tasks


def save_lesson(sid, level, title, matn, qs, tasks):
    with db:
        lid = db.execute("INSERT INTO lessons(subject_id,level,title,body) VALUES(?,?,?,?)",
                         (sid, level, title[:60], matn)).lastrowid
        for q in qs:
            add_question(lid, *q)
        for q, a, sol in tasks:
            db.execute("INSERT INTO tasks(lesson_id,q,a,sol) VALUES(?,?,?,?)", (lid, q, a, sol))
    return lid


def seed_ready():
    """tayyor/ papkasidagi tayyor darslarni bazaga qo'shadi (bor bo'lsa o'tkazib yuboradi)."""
    import importlib, pkgutil
    pk = BASE / "tayyor"
    if not pk.exists():
        return 0
    added = 0
    for mi in pkgutil.iter_modules([str(pk)]):
        try:
            mod = importlib.import_module("tayyor." + mi.name)
        except Exception as e:
            logging.warning("tayyor.%s: %s", mi.name, e)
            continue
        sub = one("SELECT id FROM subjects WHERE name=?", mod.FAN)
        if not sub:
            continue
        for L in mod.LESSONS:
            title = L["t"][:60]
            if one("SELECT 1 FROM lessons WHERE subject_id=? AND level=? AND title=?", sub["id"], mod.LEVEL, title):
                continue
            if "w" in L:
                kind = "Lug'at" if title.startswith("Lug'at") else "So'zlashgich"
                items = [{"w": w, "tr": tr, "ts": ts, "ex": ex, "et": et} for (w, tr, ts, ex, et) in L["w"]]
                topic = title.split(":", 1)[1].strip()
                body, qs, tasks = wordset_build(topic, kind, items, L.get("tip"))
            else:
                body = L["b"]
                qs = [[q, [ok] + list(bad), note] for (q, ok, bad, note) in L["q"]]
                tasks = [tuple(x) for x in L.get("v", [])]
            save_lesson(sub["id"], mod.LEVEL, title, body, qs, tasks)
            added += 1
    return added


@admin.callback_query(F.data == "adm:auto")
async def adm_auto(c: CallbackQuery):
    await c.answer()
    if not API_KEY:
        await c.message.answer("ANTHROPIC_API_KEY Railway Variables'ga qo'yilmagan.")
        return
    await c.message.answer("Qaysi fanga?", reply_markup=ikb(
        *[[(s["name"], f"adm:as:{s['id']}")] for s in rows("SELECT * FROM subjects ORDER BY id")]))


@admin.callback_query(F.data.startswith("adm:as:"))
async def adm_auto_level(c: CallbackQuery):
    await c.answer()
    await c.message.answer("Qaysi daraja uchun?", reply_markup=levels_kb(f"adm:al:{c.data.split(':')[2]}"))


@admin.callback_query(F.data.startswith("adm:al:"))
async def adm_auto_topics(c: CallbackQuery, state: FSMContext):
    await c.answer()
    _, _, sid, level = c.data.split(":")
    await state.set_state(Auto.topics)
    await state.set_data({"sid": int(sid), "level": int(level)})
    await c.message.answer("Mavzularni yozing: <b>har biri yangi qatorda</b> (bir safar 15 tagacha).\n"
                           "Masalan:\nKasrlar\nFoizlar\nProporsiya")


@admin.message(Auto.topics, F.text, ~F.text.startswith("/"))
async def adm_auto_run(m: Message, state: FSMContext):
    d = await state.get_data()
    await state.clear()
    topics = [t.strip()[:80] for t in m.text.splitlines() if t.strip()][:15]
    sub = one("SELECT name FROM subjects WHERE id=?", d["sid"])
    await m.answer(f"⏳ {len(topics)} ta dars tuzilmoqda. Tayyor bo'lgach xabar beraman.")

    async def job():
        okn, bad = 0, []
        for t in topics:
            try:
                res = None
                for _ in range(2):
                    try:
                        res = await make_lesson(sub["name"], d["level"], t)
                        break
                    except (ValueError, KeyError, IndexError, TypeError, json.JSONDecodeError):
                        continue
                if not res:
                    raise ValueError("chiqmadi")
                save_lesson(d["sid"], d["level"], t, *res)
                okn += 1
            except Exception as exc:  # noqa: BLE001
                logging.warning("Avto dars xatosi %s: %s", t, exc)
                bad.append(t)
        msg = f"✅ Tayyor: {okn} ta dars qo'shildi ({escape(sub['name'])})."
        if bad:
            msg += "\n❌ Chiqmadi: " + escape(", ".join(bad))
        await m.answer(msg)

    asyncio.create_task(job())


# ----- o'quv reja bo'yicha ommaviy dars tuzish
def plan_missing(sname, level):
    """Rejadagi, lekin bazada hali yo'q mavzular."""
    from mavzular import REJA, TIL_REJA
    sub = one("SELECT id FROM subjects WHERE name=?", sname)
    topics = (REJA.get(sname) or TIL_REJA.get(sname) or {}).get(level, [])
    have = {r["t"] for r in rows("SELECT lower(title) t FROM lessons WHERE subject_id=? AND level=?", sub["id"], level)} if sub else set()
    return sub, [t for t in topics if t[:60].lower() not in have]


@admin.callback_query(F.data == "adm:plan")
async def adm_plan(c: CallbackQuery):
    from mavzular import REJA, TIL_REJA
    await c.answer()
    if not API_KEY:
        await c.message.answer("ANTHROPIC_API_KEY Railway Variables'ga qo'yilmagan.")
        return
    kb = []
    for sname in REJA:
        miss = sum(len(plan_missing(sname, lv)[1]) for lv in (1, 2, 3))
        kb.append([(f"{sname} — yo'q: {miss} ta", f"adm:pl:{sname}")])
    for sname in TIL_REJA:
        kb.append([(f"🌍 {sname} — yo'q: {len(plan_missing(sname, 4)[1])} ta", f"adm:pg:4:{sname}")])
    await c.message.answer("📚 O'quv reja bo'yicha darslar. Qaysi fan?", reply_markup=ikb(*kb))


@admin.callback_query(F.data.startswith("adm:pl:"))
async def adm_plan_level(c: CallbackQuery):
    await c.answer()
    sname = c.data.split(":", 2)[2]
    kb = [[(f"{LEVELS[lv]} — yo'q: {len(plan_missing(sname, lv)[1])} ta", f"adm:pg:{lv}:{sname}")] for lv in (1, 2, 3)]
    kb.append([("Hammasi", f"adm:pg:0:{sname}")])
    await c.message.answer(f"{sname}: qaysi daraja?", reply_markup=ikb(*kb))


@admin.callback_query(F.data.startswith("adm:pg:"))
async def adm_plan_confirm(c: CallbackQuery):
    await c.answer()
    _, _, lv, sname = c.data.split(":", 3)
    levels = (1, 2, 3) if lv == "0" else (int(lv),)
    todo = sum(len(plan_missing(sname, l)[1]) for l in levels)
    est = sum(len(plan_missing(sname, l)[1]) * {1: 0.008, 2: 0.015, 3: 0.04, 4: 0.02}[l] for l in levels)
    if not todo:
        await c.message.answer("Bu bo'limda hamma mavzu allaqachon bor ✅")
        return
    await c.message.answer(f"{sname}: <b>{todo}</b> ta dars tuziladi (taxminan ${est:.2f}, {todo * 25 // 60 + 1} daqiqa). Boshlaymizmi?",
                           reply_markup=ikb([("✅ Boshlash", f"adm:pr2:{lv}:{sname}"), ("Bekor", "adm:end")]))


@admin.callback_query(F.data.startswith("adm:pr2:"))
async def adm_plan_run(c: CallbackQuery):
    await c.answer()
    _, _, lv, sname = c.data.split(":", 3)
    if ("plan", 0) in BUSY:
        await c.message.answer("Boshqa reja hozir tuzilmoqda, tugashini kuting.")
        return
    levels = (1, 2, 3) if lv == "0" else (int(lv),)
    jobs = []
    for l in levels:
        sub, miss = plan_missing(sname, l)
        jobs += [(sub["id"], l, t) for t in miss]
    msg = await c.message.answer(f"⏳ 0/{len(jobs)} tayyor...")
    BUSY.add(("plan", 0))

    async def one_job(sem, sid, level, topic, stat):
        async with sem:
            for attempt in range(3):
                try:
                    fn = make_wordset if topic.startswith(WS_PREFIX) else make_lesson
                    save_lesson(sid, level, topic, *(await fn(sname, level, topic)))
                    stat["ok"] += 1
                    break
                except Exception as exc:  # noqa: BLE001
                    logging.warning("Reja darsi (%s) %s: %s", topic, attempt + 1, exc)
                    await asyncio.sleep(3 * (attempt + 1))
            else:
                stat["bad"].append(topic)
            if (stat["ok"] + len(stat["bad"])) % 5 == 0:
                try:
                    await msg.edit_text(f"⏳ {stat['ok'] + len(stat['bad'])}/{len(jobs)} tayyor...")
                except TelegramAPIError:
                    pass

    async def runner():
        stat = {"ok": 0, "bad": []}
        try:
            sem = asyncio.Semaphore(3)
            await asyncio.gather(*(one_job(sem, sid, l, t, stat) for sid, l, t in jobs))
        finally:
            BUSY.discard(("plan", 0))
        text = f"✅ {sname}: {stat['ok']} ta dars qo'shildi."
        if stat["bad"]:
            text += "\n❌ Chiqmadi (qayta bosing, faqat shular tuziladi): " + escape(", ".join(stat["bad"]))
        await c.message.answer(text)

    asyncio.create_task(runner())


@admin.callback_query(F.data == "adm:end")
async def adm_end(c: CallbackQuery, state: FSMContext):
    await state.clear()
    await c.answer("Tayyor")
    await c.message.answer("Saqlandi. Panel: /admin")


@admin.callback_query(F.data.startswith("adm:pick:"))
async def adm_pick_subject(c: CallbackQuery):
    await c.answer()
    act = c.data.split(":")[2]
    subs = rows("SELECT DISTINCT s.id, s.name FROM subjects s JOIN lessons l "
                "ON l.subject_id=s.id ORDER BY s.id")
    await c.message.answer("Fanni tanlang:", reply_markup=ikb(
        *[[(s["name"], f"adm:ps:{act}:{s['id']}")] for s in subs]))


@admin.callback_query(F.data.startswith("adm:ps:"))
async def adm_pick_level(c: CallbackQuery):
    await c.answer()
    _, _, act, sid = c.data.split(":")
    await c.message.answer("Qaysi daraja?", reply_markup=ikb(
        *[[(name, f"adm:pv:{act}:{sid}:{lv}")] for lv, name in LEVELS.items()]))


@admin.callback_query(F.data.startswith("adm:pv:"))
async def adm_pick_lesson(c: CallbackQuery):
    await c.answer()
    _, _, act, sid, lv = c.data.split(":")
    items = rows("SELECT * FROM lessons WHERE subject_id=? AND level=? ORDER BY id LIMIT 90", int(sid), int(lv))
    if not items:
        await c.message.answer("Bu bo'limda dars yo'q.")
        return
    await c.message.answer("Darsni tanlang:", reply_markup=ikb(
        *[[(("🎬 " if i["video_id"] or i["video_url"] else "") + i["title"][:55], f"adm:{act}:{i['id']}")] for i in items]))


@admin.callback_query(F.data.startswith("adm:v:"))
async def adm_video_ask(c: CallbackQuery, state: FSMContext):
    await c.answer()
    lid = int(c.data.split(":")[2])
    await state.set_state(Adm.video)
    await state.set_data({"lid": lid})
    await c.message.answer("🎬 Shu dars uchun <b>video faylni</b> yuboring (Telegram'ga yuklab) yoki <b>havola</b> (https://...) yozing.")


@admin.message(Adm.video, F.video | (F.text & F.text.startswith("http")))
async def adm_video_save(m: Message, state: FSMContext):
    lid = (await state.get_data())["lid"]
    if m.video:
        run("UPDATE lessons SET video_id=?, video_url=NULL WHERE id=?", m.video.file_id, lid)
    else:
        run("UPDATE lessons SET video_url=?, video_id=NULL WHERE id=?", m.text.strip()[:500], lid)
    await state.clear()
    await m.answer("✅ Video darsga biriktirildi.")


@admin.callback_query(F.data.startswith("adm:q:"))
async def adm_q(c: CallbackQuery, state: FSMContext):
    await c.answer()
    await state.set_state(Adm.question)
    await state.set_data({"lid": int(c.data.split(":")[2])})
    await c.message.answer(Q_HELP, reply_markup=FINISH)


@admin.callback_query(F.data.startswith("adm:x:"))
async def adm_del(c: CallbackQuery):
    await c.answer()
    lesson = get_lesson(int(c.data.split(":")[2]))
    if lesson:
        await c.message.answer(
            f"«{escape(lesson['title'])}» darsi va savollari butunlay o'chsinmi?",
            reply_markup=ikb([("Ha, o'chirish", f"adm:xx:{lesson['id']}"), ("Yo'q", "adm:end")]))


@admin.callback_query(F.data.startswith("adm:xx:"))
async def adm_del_yes(c: CallbackQuery):
    lid = int(c.data.split(":")[2])
    with db:
        db.execute("DELETE FROM questions WHERE lesson_id=?", (lid,))
        db.execute("DELETE FROM lessons WHERE id=?", (lid,))
    await c.answer("O'chirildi")
    await c.message.edit_text("Dars o'chirildi 🗑")


# ---------- Boshqa xabarlar ----------
fallback = Router()


@fallback.message()
async def unknown(m: Message):
    if m.chat.type == "private":
        await m.answer("Pastdagi tugmalardan birini tanlang 👇", reply_markup=menu(m.from_user.id))


@fallback.callback_query()
async def unknown_cb(c: CallbackQuery):
    await c.answer("Bu tugma ishlamaydi.")


# ---------- Kunlik dars ----------
async def send_daily(bot: Bot):
    for u in rows("SELECT * FROM users WHERE daily=1 AND level IS NOT NULL"):
        nxt = one("SELECT id FROM lessons WHERE level=? AND id NOT IN "
                  "(SELECT lesson_id FROM done WHERE user_id=?) ORDER BY RANDOM() LIMIT 1",
                  u["level"], u["id"])
        if not nxt:
            continue
        ls = get_lesson(nxt["id"])
        for _ in range(2):
            try:
                await bot.send_message(u["id"], f"☀️ Bugungi dars: <b>{escape(ls['subject'])}, {escape(ls['title'])}</b>",
                                       reply_markup=ikb([("📖 Ochish", f"les:{ls['id']}")]))
                break
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after + 1)
            except TelegramForbiddenError:  # foydalanuvchi botni bloklagan
                run("UPDATE users SET daily=0 WHERE id=?", u["id"])
                break
            except TelegramAPIError as e:
                logging.warning("Kunlik dars yuborilmadi %s: %s", u["id"], e)
                break
        await asyncio.sleep(0.05)


async def daily_loop(bot: Bot):
    while True:
        try:
            now = datetime.now(TZ)
            today = now.date().isoformat()
            last = one("SELECT v FROM meta WHERE k='daily'")
            if now.hour == DAILY_HOUR and (not last or last["v"] != today):
                run("INSERT OR REPLACE INTO meta VALUES('daily',?)", today)
                await send_daily(bot)
        except Exception:
            logging.exception("Kunlik darsda xato")
        await asyncio.sleep(30)


_last_err = {"t": 0}


async def on_error(event):
    """Kutilmagan xato: logga yoziladi, foydalanuvchiga bildiriladi, adminga qisqa sabab yuboriladi."""
    exc = event.exception
    logging.error("Handler xatosi", exc_info=exc)
    upd = event.update
    try:
        if upd.callback_query:
            await upd.callback_query.answer("Xatolik yuz berdi. Qaytadan urinib ko'ring.", show_alert=True)
        elif upd.message:
            await upd.message.answer("Xatolik yuz berdi. Qaytadan urinib ko'ring.")
    except Exception:
        pass
    if ADMIN_ID and time.time() - _last_err["t"] > 20:
        _last_err["t"] = time.time()
        try:
            import traceback
            tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))[-1500:]
            await upd.bot.send_message(ADMIN_ID, "⚠️ Xato (adminga):\n<pre>" + escape(tb) + "</pre>", parse_mode="HTML") if getattr(upd, "bot", None) else None
        except Exception:
            pass
    return True


def make_dispatcher():
    dp = Dispatcher()
    dp.include_routers(router, admin, fallback)
    dp.errors.register(on_error)
    return dp


async def main():
    logging.basicConfig(level=logging.INFO)
    if not TOKEN or ":" not in TOKEN:
        raise SystemExit("sozlama.txt faylida BOT_TOKEN to'ldirilmagan.")
    init_db()
    try:
        n = seed_ready()
        if n:
            logging.info("Tayyor darslar qo'shildi: %s", n)
    except Exception:
        logging.exception("seed_ready")
    bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    task = asyncio.create_task(daily_loop(bot))
    try:
        await make_dispatcher().start_polling(bot)
    finally:
        task.cancel()


if __name__ == "__main__":
    asyncio.run(main())
