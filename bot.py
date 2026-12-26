"""Barcha fanlar to'garagi - Telegram bot (aiogram 3, SQLite)."""
import asyncio
import json
import logging
import os
import random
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
PRICE = int(os.getenv("DARS_NARX", "1000").strip() or 1000)      # bitta yangi dars narxi (so'm)
FREE_LESSONS = int(os.getenv("BEPUL_DARS", "2").strip() or 2)    # har kimga bepul darslar soni
CARD = os.getenv("KARTA", "").strip()
CARD_OWNER = os.getenv("KARTA_EGASI", "").strip()
API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
AI_MODEL = os.getenv("AI_MODEL", "claude-haiku-4-5").strip()
TOPUPS = [5000, 10000, 20000, 50000]
EXPLAIN_PRICE = int(os.getenv("TUSHUN_NARX", "500").strip() or 500)   # «Tushunmadim» narxi
ORDER_PRICE = int(os.getenv("MAVZU_NARX", "2000").strip() or 2000)    # mavzu buyurtma narxi
STREAK_DAYS = int(os.getenv("STREAK_KUN", "7").strip() or 7)          # shuncha kun ketma-ket = bonus dars
CERT_MIN = 5                                                          # sertifikat uchun fanda kamida shuncha dars
REF_BONUS = int(os.getenv("TAKLIF_BONUS", "1000").strip() or 1000)    # do'st taklif qilgani uchun (har ikkalasiga)
TUTOR_FREE = int(os.getenv("USTOZ_BEPUL", "3").strip() or 3)       # kuniga bepul savollar
TUTOR_PRICE = int(os.getenv("USTOZ_NARX", "300").strip() or 300)   # keyingi savollar narxi
BUSY = set()

TZ = timezone(timedelta(hours=5))  # O'zbekiston vaqti
LEVELS = {1: "1-4-sinf", 2: "5-9-sinf", 3: "10-11-sinf va abituriyent"}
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
        streak INT DEFAULT 0, last_day TEXT);
    CREATE TABLE IF NOT EXISTS wrong(user_id INT, question_id INT, ts INT,
        UNIQUE(user_id, question_id));
    CREATE TABLE IF NOT EXISTS refs(user_id INTEGER PRIMARY KEY, ref INT, paid INT DEFAULT 0);
    CREATE TABLE IF NOT EXISTS promos(code TEXT PRIMARY KEY, amount INT, max_uses INT, used INT DEFAULT 0);
    CREATE TABLE IF NOT EXISTS promo_used(user_id INT, code TEXT, UNIQUE(user_id, code));
    CREATE TABLE IF NOT EXISTS classes(id INTEGER PRIMARY KEY, code TEXT UNIQUE, name TEXT, owner INT);
    CREATE TABLE IF NOT EXISTS class_members(user_id INTEGER PRIMARY KEY, class_id INT);
    CREATE TABLE IF NOT EXISTS tutor_use(user_id INT, day TEXT, n INT DEFAULT 0, UNIQUE(user_id, day));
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
    for col in ("streak INT DEFAULT 0", "last_day TEXT", "bal INT DEFAULT 0"):
        try:
            db.execute(f"ALTER TABLE users ADD COLUMN {col}")
            db.commit()
        except sqlite3.OperationalError:
            pass
    if one("SELECT 1 FROM meta WHERE k='seeded'"):
        return
    with db:
        for name in SUBJECTS:
            db.execute("INSERT OR IGNORE INTO subjects(name) VALUES(?)", (name,))
        data = json.loads((BASE / "darslar.json").read_text(encoding="utf-8"))
        for d in data:
            sid = db.execute("SELECT id FROM subjects WHERE name=?",
                             (d["fan"],)).fetchone()[0]
            lid = db.execute(
                "INSERT INTO lessons(subject_id,level,title,body) VALUES(?,?,?,?)",
                (sid, d["daraja"], d["mavzu"], d["matn"])).lastrowid
            for text, options, note in d["savollar"]:
                add_question(lid, text, options, note)
        db.execute("INSERT INTO meta VALUES('seeded','1')")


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
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, callback_data=c) for t, c in line]
        for line in lines])


MENU = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[
    [KeyboardButton(text="📚 Fanlar"), KeyboardButton(text="🧑‍🏫 Ustoz")],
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
    text = (f"<b>{escape(lesson['subject'])}: {escape(lesson['title'])}</b>\n\n"
            f"{escape(lesson['body'])}")
    if len(text) > 4000:
        text = text[:3990] + "…"
    return text, ikb([("📝 Testni boshlash", f"test:{lesson['id']}")],
                     [("🤔 Tushunmadim", f"ex:{lesson['id']}"), ("⚔️ Bellashuv", f"duel:{lesson['id']}")])


# ---------- Foydalanuvchi ----------
class Quiz(StatesGroup):
    active = State()


@router.message(CommandStart())
async def start(m: Message, command: CommandObject, state: FSMContext):
    await state.clear()
    is_new = not one("SELECT 1 FROM users WHERE id=?", m.from_user.id)
    user = save_user(m.from_user)
    arg = command.args or ""
    if arg.startswith("d_"):
        await join_duel(m, arg[2:], state)
        return
    if arg.startswith("r_") and is_new and arg[2:].isdigit():
        ref = int(arg[2:])
        if ref != m.from_user.id and one("SELECT 1 FROM users WHERE id=?", ref):
            run("INSERT OR IGNORE INTO refs(user_id, ref) VALUES(?,?)", m.from_user.id, ref)
    if arg.startswith("s_"):
        await join_class(m, arg[2:])
    await m.answer(f"Salom, {escape(m.from_user.first_name)}! 👋\n"
                   "Bu yerda qisqa darslar o'qiysiz, test yechasiz va ball yig'asiz.",
                   reply_markup=menu(m.from_user.id))
    if not user["level"]:
        await m.answer("Darajangizni tanlang:", reply_markup=levels_kb("lvl"))


@router.message(Command("id"))
async def my_id(m: Message):
    await m.answer(f"Sizning ID raqamingiz: <code>{m.from_user.id}</code>")


@router.callback_query(F.data.startswith("lvl:"))
async def set_level(c: CallbackQuery):
    save_user(c.from_user)
    level = int(c.data.split(":")[1])
    run("UPDATE users SET level=? WHERE id=?", level, c.from_user.id)
    await c.answer("Saqlandi")
    await c.message.edit_text(f"Daraja: <b>{LEVELS[level]}</b> ✅\n"
                              "Endi «📚 Fanlar» tugmasini bosing.")


@router.message(F.text == "📚 Fanlar")
async def show_subjects(m: Message, state: FSMContext):
    await state.clear()
    user = save_user(m.from_user)
    if not user["level"]:
        await m.answer("Avval darajangizni tanlang:", reply_markup=levels_kb("lvl"))
        return
    subs = rows("SELECT s.id, s.name, COUNT(l.id) n FROM subjects s LEFT JOIN lessons l "
                "ON l.subject_id=s.id AND l.level=? GROUP BY s.id ORDER BY n=0, s.id",
                user["level"])
    await m.answer(f"Fanni tanlang ({LEVELS[user['level']]}):", reply_markup=ikb(
        *[[(f"{s['name']} ({s['n']} dars)" if s["n"] else f"{s['name']} (tez orada)",
            f"sub:{s['id']}")] for s in subs]))


PAGE = 8


def lessons_page(uid, sid, level, page):
    items = rows("SELECT l.id, l.title, d.user_id done, u.user_id op FROM lessons l "
                 "LEFT JOIN done d ON d.lesson_id=l.id AND d.user_id=? "
                 "LEFT JOIN unlocked u ON u.lesson_id=l.id AND u.user_id=? "
                 "WHERE l.subject_id=? AND l.level=? ORDER BY l.id", uid, uid, sid, level)
    pages = max(1, -(-len(items) // PAGE))
    page = min(max(page, 0), pages - 1)
    kb = [[(("✅ " if i["done"] else "📖 " if i["op"] else "🔒 ") + i["title"][:50], f"les:{i['id']}")]
          for i in items[page * PAGE:(page + 1) * PAGE]]
    nav = []
    if page > 0:
        nav.append(("◀️", f"lp:{sid}:{page - 1}"))
    if page < pages - 1:
        nav.append(("▶️", f"lp:{sid}:{page + 1}"))
    if nav:
        kb.append(nav)
    return items, ikb(*kb), page, pages


@router.callback_query(F.data.startswith("sub:"))
async def show_lessons(c: CallbackQuery):
    user = save_user(c.from_user)
    sid = int(c.data.split(":")[1])
    items, kb, _, _ = lessons_page(user["id"], sid, user["level"], 0)
    if not items:
        await c.answer("Bu fanda darslar tez orada qo'shiladi.", show_alert=True)
        return
    await c.answer()
    await c.message.answer(f"Darsni tanlang:\n(📖 ochilgan, 🔒 yangi — narxi {PRICE} so'm, "
                           f"dastlabki {FREE_LESSONS} ta dars bepul)", reply_markup=kb)


@router.callback_query(F.data.startswith("lp:"))
async def lessons_nav(c: CallbackQuery):
    user = save_user(c.from_user)
    _, sid, page = c.data.split(":")
    items, kb, _, _ = lessons_page(user["id"], int(sid), user["level"], int(page))
    await c.answer()
    try:
        await c.message.edit_reply_markup(reply_markup=kb)
    except TelegramBadRequest:
        pass


def is_open(uid, lid):
    return bool(one("SELECT 1 FROM unlocked WHERE user_id=? AND lesson_id=?", uid, lid))


def free_left(uid):
    used = one("SELECT COUNT(*) n FROM unlocked WHERE user_id=? AND paid=0", uid)["n"]
    return used < FREE_LESSONS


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
        if uid == ADMIN_ID or free_left(uid):
            unlock(uid, lid, 0)
        elif user["bal"] >= PRICE:
            await c.answer()
            await c.message.answer(
                f"🔒 <b>{escape(lesson['title'])}</b>\nBu yangi dars: <b>{PRICE} so'm</b>.\n"
                f"Balansingiz: {user['bal']} so'm.\nOchilgan darsni qayta ko'rish va test bepul.",
                reply_markup=ikb([("✅ Ochish", f"buy:{lid}")]))
            return
        else:
            await c.answer()
            await c.message.answer(
                f"🔒 <b>{escape(lesson['title'])}</b>\nBu yangi dars: <b>{PRICE} so'm</b>.\n"
                f"Balansingiz: {user['bal']} so'm — yetarli emas.",
                reply_markup=ikb([("💳 Balansni to'ldirish", "bal")]))
            return
    await c.answer()
    text, kb = lesson_view(lesson)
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
        ok = run("UPDATE users SET bal=bal-? WHERE id=? AND bal>=?", PRICE, uid, PRICE).rowcount
        if not ok:
            await c.answer("Balans yetarli emas.", show_alert=True)
            return
        unlock(uid, lid, PRICE)
    await c.answer("Ochildi ✅")
    text, kb = lesson_view(lesson)
    await c.message.answer(text, reply_markup=kb)


# ---------- Test ----------
async def begin_quiz(m: Message, state: FSMContext, lesson_id, duel=None, only=None):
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
    await state.set_data({"run": secrets.token_hex(3), "ids": ids, "pos": 0,
                          "score": 0, "earned": 0, "lesson": lesson_id, "duel": duel})
    await ask(m, state)


async def ask(m: Message, state: FSMContext):
    d = await state.get_data()
    q = one("SELECT * FROM questions WHERE id=?", d["ids"][d["pos"]])
    if not q:
        await state.clear()
        await m.answer("Bu test o'zgartirildi. Darsni qaytadan oching.")
        return
    options = json.loads(q["options"])
    order = list(range(len(options)))
    random.shuffle(order)
    await state.update_data(order=order)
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
    await begin_quiz(c.message, state, int(c.data.split(":")[1]))


@router.callback_query(F.data.startswith("ans:"))
async def answer(c: CallbackQuery, state: FSMContext):
    _, run_id, pos, choice = c.data.split(":")
    d = await state.get_data()
    if d.get("run") != run_id or d["pos"] != int(pos):
        await c.answer("Bu savol eskirgan. Testni qaytadan boshlang.")
        return
    # Avval holatni oldinga suramiz: ikki marta bosilsa ham bir marta hisoblanadi.
    right = d["order"][int(choice)] == 0
    d["pos"] += 1
    d["score"] += right
    await state.set_data(d)
    qid = d["ids"][int(pos)]
    if right:
        run("DELETE FROM wrong WHERE user_id=? AND question_id=?", c.from_user.id, qid)
    else:
        run("INSERT OR IGNORE INTO wrong VALUES(?,?,?)", c.from_user.id, qid, int(time.time()))
    if right:
        # Bitta savol uchun ball haftasiga bir marta beriladi.
        got = run("INSERT OR IGNORE INTO points VALUES(?,?,?,?,?)",
                  c.from_user.id, qid, POINTS, int(time.time()), week_start()).rowcount
        d["earned"] += POINTS * got
        await state.set_data(d)
    await c.answer("To'g'ri! ✅" if right else "Xato ❌")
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
        await ask(c.message, state)
        return
    await state.clear()
    total = len(d["ids"])
    new_done = False
    if d["lesson"] and d["score"] * 2 >= total:
        new_done = bool(run("INSERT OR IGNORE INTO done VALUES(?,?)", c.from_user.id, d["lesson"]).rowcount)
    streak, bonus = touch_streak(c.from_user.id)
    await pay_referral(c)
    mood = ("🏅 A'lo!" if d["score"] == total else
            "👍 Yaxshi!" if d["score"] * 2 >= total else "📖 Darsni yana bir o'qib chiqing.")
    extra = f"\n🔥 Ketma-ket: <b>{streak}</b> kun"
    if bonus:
        extra += f"\n🎁 {streak} kun ketma-ket! Balansingizga <b>{PRICE} so'm</b> (1 ta dars) qo'shildi."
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
    bonus = st % STREAK_DAYS == 0
    if bonus:
        run("UPDATE users SET bal=bal+? WHERE id=?", PRICE, uid)
    return st, bonus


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
    paid = uid != ADMIN_ID
    if paid and not charge(uid, EXPLAIN_PRICE):
        await c.answer()
        await c.message.answer(f"Soddaroq tushuntirish: <b>{EXPLAIN_PRICE} so'm</b>. Balansingiz: {user['bal']} so'm — yetarli emas.",
                               reply_markup=ikb([("💳 Balansni to'ldirish", "bal")]))
        return
    await c.answer()
    BUSY.add(key)
    try:
        if cached:
            text = cached["body"]
        else:
            wait = await c.message.answer("⏳ Soddaroq qilib tushuntirilmoqda...")
            text = (await ai_call(
                f"Fan: {lesson['subject']}. Auditoriya: {LEVEL_DESC[lesson['level']]}.\nQuyidagi dars matnini o'quvchi tushunmadi. "
                "Uni o'zbek tilida (lotin yozuvi) ancha SODDA qilib, qadam-baqadam, boshqa hayotiy misol bilan qayta tushuntir. "
                "Oxirida 2 qatorli xulosa yoz. Markdown belgilari (*, #) ishlatma. 1200 belgidan oshmasin.\n\n"
                f"Mavzu: {lesson['title']}\n{lesson['body']}", 1200)).strip()[:3500]
            run("INSERT OR REPLACE INTO explain VALUES(?,?)", lid, text)
            try:
                await wait.delete()
            except TelegramAPIError:
                pass
        await c.message.answer("🤔 <b>Soddaroq tushuntirish</b>\n\n" + escape(text))
    except Exception as exc:  # noqa: BLE001
        logging.warning("Tushuntirish xatosi: %s", exc)
        if paid:
            refund(uid, EXPLAIN_PRICE)
        await c.message.answer("❌ Tayyorlab bo'lmadi, pul balansga qaytarildi. Birozdan so'ng qayta urinib ko'ring.")
    finally:
        BUSY.discard(key)


# ---------- Mavzu buyurtma ----------
class Order(StatesGroup):
    topic = State()


@router.message(F.text == "✍️ Mavzu buyurtma")
async def order_start(m: Message, state: FSMContext):
    await state.clear()
    user = save_user(m.from_user)
    if not user["level"]:
        await m.answer("Avval darajangizni tanlang:", reply_markup=levels_kb("lvl"))
        return
    if not API_KEY:
        await m.answer("Bu xizmat hozir ishlamaydi.")
        return
    await m.answer(f"✍️ Kerakli mavzu bo'yicha dars va test tuzib beramiz.\nNarxi: <b>{ORDER_PRICE} so'm</b>. "
                   f"Balansingiz: {user['bal']} so'm.\n\nQaysi fandan?",
                   reply_markup=ikb(*[[(s["name"], f"ord:{s['id']}")] for s in rows("SELECT * FROM subjects ORDER BY id")]))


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
        matn, qs = None, None
        for _ in range(2):
            try:
                matn, qs = await make_lesson(sub["name"], user["level"], topic)
                break
            except (ValueError, KeyError, IndexError, TypeError, json.JSONDecodeError):
                continue
        if not matn:
            raise ValueError("chiqmadi")
        with db:
            lid = db.execute("INSERT INTO lessons(subject_id,level,title,body) VALUES(?,?,?,?)",
                             (sid, user["level"], topic[:60], matn)).lastrowid
            for q in qs:
                add_question(lid, *q)
        unlock(uid, lid, ORDER_PRICE if paid else 0)
        try:
            await wait.delete()
        except TelegramAPIError:
            pass
        text, kb = lesson_view(get_lesson(lid))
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


# ---------- Do'st taklif qilish ----------
async def pay_referral(c: CallbackQuery):
    """Taklif qilingan o'quvchi birinchi testni tugatganda ikkalasiga bonus."""
    r = one("SELECT ref FROM refs WHERE user_id=? AND paid=0", c.from_user.id)
    if not r or not run("UPDATE refs SET paid=1 WHERE user_id=? AND paid=0", c.from_user.id).rowcount:
        return
    run("UPDATE users SET bal=bal+? WHERE id IN (?,?)", REF_BONUS, c.from_user.id, r["ref"])
    await c.message.answer(f"🎁 Do'stingiz taklifi uchun balansingizga <b>{REF_BONUS} so'm</b> qo'shildi.")
    try:
        await c.bot.send_message(r["ref"], f"🎁 Taklif qilgan do'stingiz birinchi testni tugatdi. "
                                 f"Balansingizga <b>{REF_BONUS} so'm</b> qo'shildi.")
    except TelegramAPIError:
        pass


@router.callback_query(F.data == "invite")
async def invite(c: CallbackQuery):
    save_user(c.from_user)
    me = await c.bot.me()
    n = one("SELECT COUNT(*) n FROM refs WHERE ref=? AND paid=1", c.from_user.id)["n"]
    await c.answer()
    await c.message.answer(f"👥 <b>Do'st taklif qilish</b>\nShu havola orqali kirgan do'stingiz birinchi testni tugatsa, "
                           f"ikkalangizga <b>{REF_BONUS} so'm</b> beriladi.\n\n"
                           f"https://t.me/{me.username}?start=r_{c.from_user.id}\n\nTaklif qilganlar: {n} ta")


# ---------- Promo-kod ----------
class Promo(StatesGroup):
    code = State()


@router.callback_query(F.data == "promo")
async def promo_ask(c: CallbackQuery, state: FSMContext):
    save_user(c.from_user)
    await state.set_state(Promo.code)
    await c.answer()
    await c.message.answer("🎁 Promo-kodni yozing. Bekor qilish: «📚 Fanlar».")


@router.message(Promo.code, F.text, ~F.text.startswith("/"), ~F.text.in_(MENU_TEXTS))
async def promo_use(m: Message, state: FSMContext):
    code = m.text.strip().upper()[:30]
    uid = m.from_user.id
    p = one("SELECT * FROM promos WHERE code=?", code)
    if not p:
        await m.answer("Bunday promo-kod yo'q. Qayta yozing yoki «📚 Fanlar» ni bosing.")
        return
    if not run("INSERT OR IGNORE INTO promo_used VALUES(?,?)", uid, code).rowcount:
        await state.clear()
        await m.answer("Siz bu kodni ishlatgansiz.", reply_markup=menu(uid))
        return
    if not run("UPDATE promos SET used=used+1 WHERE code=? AND used<max_uses", code).rowcount:
        run("DELETE FROM promo_used WHERE user_id=? AND code=?", uid, code)
        await state.clear()
        await m.answer("Bu kodning limiti tugagan.", reply_markup=menu(uid))
        return
    run("UPDATE users SET bal=bal+? WHERE id=?", p["amount"], uid)
    await state.clear()
    await m.answer(f"✅ Balansingizga <b>{p['amount']} so'm</b> qo'shildi!", reply_markup=menu(uid))


# ---------- Sinf (maktab uchun guruh reytingi) ----------
class Cls(StatesGroup):
    name = State()


def my_class(uid):
    return one("SELECT c.* FROM classes c JOIN class_members m ON m.class_id=c.id WHERE m.user_id=?", uid)


async def class_text(bot, c):
    me = await bot.me()
    top = rows("SELECT u.id, u.name, COALESCE(SUM(p.pts),0) s FROM class_members m JOIN users u ON u.id=m.user_id "
               "LEFT JOIN points p ON p.user_id=u.id AND p.ts>=? WHERE m.class_id=? GROUP BY u.id "
               "ORDER BY s DESC, u.name LIMIT 20", week_start(), c["id"])
    n = one("SELECT COUNT(*) n FROM class_members WHERE class_id=?", c["id"])["n"]
    medals = ["🥇", "🥈", "🥉"]
    lines = "\n".join(f"{medals[i] if i < 3 else f'{i + 1}.'} {escape(u['name'])}: {u['s']} ball" for i, u in enumerate(top))
    return (f"🏫 <b>{escape(c['name'])}</b> — {n} o'quvchi\n<b>Hafta reytingi</b>\n\n{lines}\n\n"
            f"Sinfga qo'shilish havolasi:\nhttps://t.me/{me.username}?start=s_{c['code']}")


@router.callback_query(F.data == "cls")
async def class_view(c: CallbackQuery, state: FSMContext):
    await state.clear()
    save_user(c.from_user)
    await c.answer()
    mine = my_class(c.from_user.id)
    if mine:
        kb = ikb([("🚪 Sinfdan chiqish", "clsout")]) if mine["owner"] != c.from_user.id else None
        await c.message.answer(await class_text(c.bot, mine), reply_markup=kb)
        return
    await c.message.answer("🏫 Sinf o'qituvchi yoki sinf rahbari ochadi: o'quvchilar havola orqali qo'shiladi va "
                           "sinf ichida alohida reyting ko'rinadi.", reply_markup=ikb([("➕ Sinf ochish", "clsnew")]))


@router.callback_query(F.data == "clsnew")
async def class_new(c: CallbackQuery, state: FSMContext):
    if my_class(c.from_user.id):
        await c.answer("Siz allaqachon sinfdasiz.", show_alert=True)
        return
    await state.set_state(Cls.name)
    await c.answer()
    await c.message.answer("Sinf nomini yozing (masalan: <i>7-A sinf, 12-maktab</i>):")


@router.message(Cls.name, F.text, ~F.text.startswith("/"), ~F.text.in_(MENU_TEXTS))
async def class_create(m: Message, state: FSMContext):
    name = " ".join(m.text.split())[:50]
    if len(name) < 2:
        await m.answer("Nomi qisqa. Qayta yozing.")
        return
    await state.clear()
    if my_class(m.from_user.id):
        return
    code = secrets.token_hex(4)
    cid = run("INSERT INTO classes(code,name,owner) VALUES(?,?,?)", code, name, m.from_user.id).lastrowid
    run("INSERT OR REPLACE INTO class_members VALUES(?,?)", m.from_user.id, cid)
    await m.answer("✅ Sinf ochildi.\n\n" + await class_text(m.bot, one("SELECT * FROM classes WHERE id=?", cid)),
                   reply_markup=menu(m.from_user.id))


async def join_class(m: Message, code):
    cl = one("SELECT * FROM classes WHERE code=?", code)
    if not cl:
        await m.answer("Sinf topilmadi.")
        return
    if my_class(m.from_user.id):
        await m.answer("Siz allaqachon sinfdasiz.")
        return
    run("INSERT OR REPLACE INTO class_members VALUES(?,?)", m.from_user.id, cl["id"])
    await m.answer(f"✅ Siz <b>{escape(cl['name'])}</b> sinfiga qo'shildingiz.")


@router.callback_query(F.data == "clsout")
async def class_out(c: CallbackQuery):
    mine = my_class(c.from_user.id)
    if mine and mine["owner"] != c.from_user.id:
        run("DELETE FROM class_members WHERE user_id=?", c.from_user.id)
        await c.answer("Chiqdingiz")
        await c.message.answer("Siz sinfdan chiqdingiz.")
    else:
        await c.answer()


# ---------- Ustoz (savol-javob) ----------
class Tutor(StatesGroup):
    chat = State()


TUTOR_SYS = ("Sen «Ustoz» — maktab o'quvchilari va abituriyentlar uchun o'quv yordamchisan. O'quvchi darajasi: {lvl}. "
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
    save_user(m.from_user)
    if not API_KEY:
        await m.answer("Bu xizmat hozir ishlamaydi.")
        return
    _, n = tutor_today(m.from_user.id)
    left = max(0, TUTOR_FREE - n)
    await state.set_state(Tutor.chat)
    await state.set_data({"h": []})
    await m.answer("🧑‍🏫 <b>Ustoz</b> sizning savollaringizga javob beradi: masala, qoida yoki tushunmagan mavzu.\n\n"
                   "Savolni yozing yoki <b>masala rasmini</b> yuboring.\n"
                   f"Bugun bepul savol: {left} ta. Keyingisi {TUTOR_PRICE} so'm.\n"
                   "Chiqish uchun pastdagi istalgan tugmani bosing.")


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
    day, n = tutor_today(uid)
    paid = uid != ADMIN_ID and n >= TUTOR_FREE
    if paid and not charge(uid, TUTOR_PRICE):
        await m.answer(f"Bugungi {TUTOR_FREE} ta bepul savol tugadi. Keyingi savol: <b>{TUTOR_PRICE} so'm</b>. "
                       f"Balansingiz: {user['bal']} so'm — yetarli emas.",
                       reply_markup=ikb([("💳 Balansni to'ldirish", "bal")]))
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
        ans = (await ai_chat(TUTOR_SYS.format(lvl=LEVELS.get(user["level"], "maktab")), msgs)).strip()[:3800]
        run("INSERT INTO tutor_use(user_id,day,n) VALUES(?,?,1) ON CONFLICT(user_id,day) DO UPDATE SET n=n+1", uid, day)
        h += [{"role": "user", "content": q or "(rasm)"}, {"role": "assistant", "content": ans}]
        await state.update_data(h=h[-8:])
        await m.answer(escape(ans))
    except Exception as exc:  # noqa: BLE001
        logging.warning("Ustoz xatosi: %s", exc)
        if paid:
            refund(uid, TUTOR_PRICE)
        await m.answer("❌ Javob tayyorlanmadi" + (", pul qaytarildi" if paid else "") + ". Birozdan so'ng qayta yuboring.")
    finally:
        BUSY.discard(key)


# ---------- Balans va to'lov ----------
class Pay(StatesGroup):
    check = State()


def bal_text(uid):
    u = one("SELECT bal FROM users WHERE id=?", uid)
    card = (f"Karta: <code>{escape(CARD)}</code>\n{escape(CARD_OWNER)}\n\n" if CARD else
            "To'lov kartasi hali sozlanmagan.\n\n")
    return (f"💳 <b>Balans: {u['bal']} so'm</b>\nYangi dars narxi: {PRICE} so'm. "
            f"Ochilgan darslar va testlar bepul.\n\n{card}"
            "To'ldirish uchun summani tanlang, kartaga o'tkazing va chek rasmini yuboring.")


def bal_kb():
    rows_ = [[(f"{a} so'm", f"pay:{a}") for a in TOPUPS[:2]], [(f"{a} so'm", f"pay:{a}") for a in TOPUPS[2:]],
             [("🎁 Promo-kod", "promo")]]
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
    text = (f"👤 <b>{escape(u['name'])}</b>\nDaraja: {LEVELS.get(u['level'], 'tanlanmagan')}\n"
            f"Tugatilgan darslar: {n}\nJami ball: {pts}\nBalans: {u['bal']} so'm\n"
            f"🔥 Ketma-ket kunlar: {u['streak'] or 0}\n"
            f"Kunlik dars: {'yoqilgan' if u['daily'] else 'o‘chirilgan'}")
    return text, ikb([("Darajani o'zgartirish", "chlvl")],
                     [("👥 Do'st taklif qilish", "invite"), ("🏫 Sinfim", "cls")],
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
    await c.message.answer("Darajangizni tanlang:", reply_markup=levels_kb("lvl"))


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


@admin.message(Command("promo"))
async def adm_promo(m: Message, command: CommandObject):
    """/promo KOD SUMMA SONI — masalan: /promo YANGIYIL 3000 50"""
    try:
        code, amount, n = (command.args or "").split()
        code, amount, n = code.upper()[:30], int(amount), int(n)
        assert amount > 0 and n > 0
    except (ValueError, AssertionError):
        await m.answer("Format: <code>/promo KOD SUMMA SONI</code>\nMasalan: <code>/promo YANGIYIL 3000 50</code>")
        return
    run("INSERT OR REPLACE INTO promos(code,amount,max_uses,used) VALUES(?,?,?,COALESCE((SELECT used FROM promos WHERE code=?),0))",
        code, amount, n, code)
    await m.answer(f"✅ Promo-kod: <code>{code}</code> — {amount} so'm, {n} kishi uchun.")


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


LEVEL_DESC = {1: "1-4-sinf o'quvchilari (juda sodda, qisqa gaplar)",
              2: "5-9-sinf o'quvchilari",
              3: "10-11-sinf o'quvchilari va abituriyentlar (chuqurroq, DTM uslubida)"}


async def make_lesson(subject, level, topic):
    """Tizim orqali dars va savollar tuzadi. (matn, [[savol,[javoblar],izoh]]) qaytaradi."""
    prompt = (f"Fan: {subject}. Auditoriya: {LEVEL_DESC[level]}. Mavzu: {topic}.\n"
              "O'zbek tilida (lotin yozuvi) qisqa dars tuz. Agar bu chet tili yoki rus tili fani bo'lsa, tushuntirishni o'zbekcha yoz, "
              "misollar va qoidalarni esa o'sha tilda (tarjimasi bilan) keltir.\n"
              "1) 'matn': 700-1400 belgi. Tushuntirish, 1-2 aniq misol va 'Eslab qoling' bandi. Markdown belgilari (*, #) ishlatma.\n"
              "2) 'savollar': aynan 6 ta test savoli. Har biri [savol, [to'g'ri javob, xato1, xato2, xato3], izoh]. "
              "To'g'ri javob HAR DOIM birinchi. To'g'ri javob boshqalaridan uzunroq bo'lmasin; xato javoblar ishonarli bo'lsin. "
              "Har savolni o'zing yechib tekshir, bahsli yoki noaniq savol yozma. Uydirma fakt yozma.\n"
              'Faqat JSON: {"matn":"...","savollar":[["savol",["to\'g\'ri","x1","x2","x3"],"izoh"]]}')
    txt = await ai_call(prompt, 3500)
    j = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])
    matn = str(j["matn"]).strip()[:2800]
    qs = []
    for q in j["savollar"]:
        text, opts, note = str(q[0]).strip(), [str(o).strip() for o in q[1]][:4], str(q[2] if len(q) > 2 else "").strip()
        if text and len(opts) >= 3 and all(opts) and len(set(opts)) == len(opts):
            qs.append([text[:300], opts, note[:300]])
    if len(matn) < 200 or len(qs) < 4:
        raise ValueError("Dars to'liq chiqmadi")
    return matn, qs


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
                matn, qs = None, None
                for _ in range(2):
                    try:
                        matn, qs = await make_lesson(sub["name"], d["level"], t)
                        break
                    except (ValueError, KeyError, IndexError, TypeError, json.JSONDecodeError):
                        continue
                if not matn:
                    raise ValueError("chiqmadi")
                with db:
                    lid = db.execute("INSERT INTO lessons(subject_id,level,title,body) VALUES(?,?,?,?)",
                                     (d["sid"], d["level"], t[:60], matn)).lastrowid
                    for q in qs:
                        add_question(lid, *q)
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
    from mavzular import REJA
    sub = one("SELECT id FROM subjects WHERE name=?", sname)
    topics = REJA.get(sname, {}).get(level, [])
    have = {r["t"] for r in rows("SELECT lower(title) t FROM lessons WHERE subject_id=? AND level=?", sub["id"], level)} if sub else set()
    return sub, [t for t in topics if t[:60].lower() not in have]


@admin.callback_query(F.data == "adm:plan")
async def adm_plan(c: CallbackQuery):
    from mavzular import REJA
    await c.answer()
    if not API_KEY:
        await c.message.answer("ANTHROPIC_API_KEY Railway Variables'ga qo'yilmagan.")
        return
    kb = []
    for sname in REJA:
        miss = sum(len(plan_missing(sname, lv)[1]) for lv in (1, 2, 3))
        kb.append([(f"{sname} — yo'q: {miss} ta", f"adm:pl:{sname}")])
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
    if not todo:
        await c.message.answer("Bu bo'limda hamma mavzu allaqachon bor ✅")
        return
    await c.message.answer(f"{sname}: <b>{todo}</b> ta dars tuziladi (taxminan ${todo * 0.012:.2f}, {todo * 40 // 60 + 1} daqiqa). Boshlaymizmi?",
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
                    matn, qs = await make_lesson(sname, level, topic)
                    with db:
                        lid = db.execute("INSERT INTO lessons(subject_id,level,title,body) VALUES(?,?,?,?)",
                                         (sid, level, topic[:60], matn)).lastrowid
                        for q in qs:
                            add_question(lid, *q)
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
async def adm_pick_lesson(c: CallbackQuery):
    await c.answer()
    _, _, act, sid = c.data.split(":")
    items = rows("SELECT * FROM lessons WHERE subject_id=? ORDER BY level, id DESC LIMIT 90",
                 int(sid))
    await c.message.answer("Darsni tanlang:", reply_markup=ikb(
        *[[(f"{LEVELS[i['level']].split()[0]}: {i['title']}", f"adm:{act}:{i['id']}")]
          for i in items]))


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


def make_dispatcher():
    dp = Dispatcher()
    dp.include_routers(router, admin, fallback)
    return dp


async def main():
    logging.basicConfig(level=logging.INFO)
    if not TOKEN or ":" not in TOKEN:
        raise SystemExit("sozlama.txt faylida BOT_TOKEN to'ldirilmagan.")
    init_db()
    bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    task = asyncio.create_task(daily_loop(bot))
    try:
        await make_dispatcher().start_polling(bot)
    finally:
        task.cancel()


if __name__ == "__main__":
    asyncio.run(main())
