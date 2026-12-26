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

import aiohttp
from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.exceptions import (TelegramAPIError, TelegramBadRequest,
                                TelegramForbiddenError, TelegramRetryAfter)
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (BufferedInputFile, CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, KeyboardButton, Message,
                           ReplyKeyboardMarkup)
from dotenv import load_dotenv

import rasmlar

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / "sozlama.txt", encoding="utf-8-sig")
TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "0").strip() or 0)
DAILY_HOUR = int(os.getenv("DARS_SOATI", "9").strip() or 9)
DB_PATH = os.getenv("DB_PATH", str(BASE / "togarak.db"))

# AI ustoz: kalit kiritilmasa, tugmasi ko'rinmaydi.
AI_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
AI_MODEL = os.getenv("AI_MODEL", "").strip() or "claude-haiku-5-5"
AI_USER_LIMIT = int(os.getenv("AI_KUNLIK_LIMIT", "").strip() or 10)
AI_TOTAL_LIMIT = int(os.getenv("AI_UMUMIY_LIMIT", "").strip() or 200)
CERT_LESSONS, CERT_PERCENT = 5, 70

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
        level INT, daily INT DEFAULT 1);
    CREATE TABLE IF NOT EXISTS points(user_id INT, question_id INT, pts INT,
        ts INT, UNIQUE(user_id, question_id));
    CREATE TABLE IF NOT EXISTS done(user_id INT, lesson_id INT,
        UNIQUE(user_id, lesson_id));
    CREATE TABLE IF NOT EXISTS duels(id INTEGER PRIMARY KEY, code TEXT UNIQUE,
        lesson_id INT, a INT, a_score INT, b INT, b_score INT);
    CREATE TABLE IF NOT EXISTS wrong(user_id INT, question_id INT,
        UNIQUE(user_id, question_id));
    CREATE TABLE IF NOT EXISTS days(user_id INT, day TEXT, UNIQUE(user_id, day));
    CREATE TABLE IF NOT EXISTS reports(user_id INT, question_id INT,
        UNIQUE(user_id, question_id));
    CREATE TABLE IF NOT EXISTS ai_use(user_id INT, day TEXT, n INT,
        UNIQUE(user_id, day));
    CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
    """)
    # Har bir dars fayli faqat bir marta yuklanadi: eski ballar va darslar saqlanadi.
    for key, file in (("seeded", "darslar.json"), ("seeded2", "darslar2.json")):
        if not one("SELECT 1 FROM meta WHERE k=?", key):
            load_lessons(key, file)


def load_lessons(key, file):
    data = json.loads((BASE / file).read_text(encoding="utf-8"))
    with db:
        for name in SUBJECTS:
            db.execute("INSERT OR IGNORE INTO subjects(name) VALUES(?)", (name,))
        for d in data:
            sid = db.execute("SELECT id FROM subjects WHERE name=?",
                             (d["fan"],)).fetchone()[0]
            lid = db.execute(
                "INSERT INTO lessons(subject_id,level,title,body) VALUES(?,?,?,?)",
                (sid, d["daraja"], d["mavzu"], d["matn"])).lastrowid
            for text, options, note in d["savollar"]:
                add_question(lid, text, options, note)
        db.execute("INSERT INTO meta VALUES(?,'1')", (key,))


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


def today():
    return datetime.now(TZ).date().isoformat()


def streak(uid):
    days = {r["day"] for r in rows("SELECT day FROM days WHERE user_id=?", uid)}
    day = datetime.now(TZ).date()
    if day.isoformat() not in days:  # bugun hali yechmagan bo'lsa, seriya uzilmaydi
        day -= timedelta(days=1)
    n = 0
    while day.isoformat() in days:
        n += 1
        day -= timedelta(days=1)
    return n


def week_top(start, end, limit):
    return rows("SELECT u.id, u.name, SUM(p.pts) s FROM points p JOIN users u "
                "ON u.id=p.user_id WHERE p.ts>=? AND p.ts<? GROUP BY u.id "
                "ORDER BY s DESC, MAX(p.ts) LIMIT ?", start, end, limit)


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
    [KeyboardButton(text="📚 Fanlar")],
    [KeyboardButton(text="🎲 Aralash test"), KeyboardButton(text="🔁 Xatolarim")],
    [KeyboardButton(text="🏆 Reyting"), KeyboardButton(text="👤 Profil")],
    *([[KeyboardButton(text="🤖 AI ustoz")]] if AI_KEY else [])])


def levels_kb(prefix):
    return ikb(*[[(name, f"{prefix}:{n}")] for n, name in LEVELS.items()])


def lesson_view(lesson):
    text = (f"<b>{escape(lesson['subject'])}: {escape(lesson['title'])}</b>\n\n"
            f"{escape(lesson['body'])}")
    return text, ikb([("📝 Testni boshlash", f"test:{lesson['id']}")],
                     [("⚔️ Do'st bilan bellashuv", f"duel:{lesson['id']}")])


# ---------- Foydalanuvchi ----------
class Quiz(StatesGroup):
    active = State()


@router.message(CommandStart())
async def start(m: Message, command: CommandObject, state: FSMContext):
    await state.clear()
    user = save_user(m.from_user)
    if command.args and command.args.startswith("d_"):
        await join_duel(m, command.args[2:], state)
        return
    await m.answer(f"Salom, {escape(m.from_user.first_name)}! 👋\n"
                   "Bu yerda qisqa darslar o'qiysiz, test yechasiz va ball yig'asiz.",
                   reply_markup=MENU)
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


@router.callback_query(F.data.startswith("sub:"))
async def show_lessons(c: CallbackQuery):
    user = save_user(c.from_user)
    items = rows("SELECT l.id, l.title, d.user_id done FROM lessons l LEFT JOIN done d "
                 "ON d.lesson_id=l.id AND d.user_id=? "
                 "WHERE l.subject_id=? AND l.level=? ORDER BY l.id",
                 user["id"], int(c.data.split(":")[1]), user["level"])
    if not items:
        await c.answer("Bu fanda darslar tez orada qo'shiladi.", show_alert=True)
        return
    await c.answer()
    await c.message.answer("Darsni tanlang:", reply_markup=ikb(
        *[[(("✅ " if i["done"] else "📖 ") + i["title"], f"les:{i['id']}")]
          for i in items]))


@router.callback_query(F.data.startswith("les:"))
async def show_lesson(c: CallbackQuery):
    lesson = get_lesson(int(c.data.split(":")[1]))
    if not lesson:
        await c.answer("Bu dars o'chirilgan.", show_alert=True)
        return
    await c.answer()
    text, kb = lesson_view(lesson)
    await c.message.answer(text, reply_markup=kb)


# ---------- Test ----------
async def begin_quiz(m: Message, state: FSMContext, lesson_id, duel=None, ids=None):
    if ids is None:
        ids = [r["id"] for r in rows("SELECT id FROM questions WHERE lesson_id=?", lesson_id)]
    if not ids:
        await m.answer("Bu darsda hali test yo'q.")
        return
    random.shuffle(ids)
    await state.set_state(Quiz.active)
    await state.set_data({"run": secrets.token_hex(3), "ids": ids[:10], "pos": 0,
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


@router.message(F.text == "🎲 Aralash test")
async def mixed_test(m: Message, state: FSMContext):
    await state.clear()
    user = save_user(m.from_user)
    if not user["level"]:
        await m.answer("Avval darajangizni tanlang:", reply_markup=levels_kb("lvl"))
        return
    ids = [r["id"] for r in rows("SELECT q.id FROM questions q JOIN lessons l "
           "ON l.id=q.lesson_id WHERE l.level=? ORDER BY RANDOM() LIMIT 10", user["level"])]
    await m.answer("🎲 Barcha fanlardan aralash savollar. Omad!")
    await begin_quiz(m, state, None, ids=ids)


@router.message(F.text == "🔁 Xatolarim")
async def mistakes(m: Message, state: FSMContext):
    await state.clear()
    save_user(m.from_user)
    ids = [r["id"] for r in rows("SELECT q.id FROM wrong w JOIN questions q "
           "ON q.id=w.question_id WHERE w.user_id=? ORDER BY RANDOM() LIMIT 10",
           m.from_user.id)]
    if not ids:
        await m.answer("Tuzatilmagan xatongiz yo'q. 👏")
        return
    await m.answer("🔁 Oldin xato qilgan savollaringiz. To'g'ri javob bersangiz, "
                   "savol ro'yxatdan chiqadi.")
    await begin_quiz(m, state, None, ids=ids)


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
        # Bitta savol uchun ball faqat bir marta beriladi.
        got = run("INSERT OR IGNORE INTO points VALUES(?,?,?,?)",
                  c.from_user.id, qid, POINTS, int(time.time())).rowcount
        d["earned"] += POINTS * got
        await state.set_data(d)
        run("DELETE FROM wrong WHERE user_id=? AND question_id=?", c.from_user.id, qid)
    else:
        run("INSERT OR IGNORE INTO wrong VALUES(?,?)", c.from_user.id, qid)
    await c.answer("To'g'ri! ✅" if right else "Xato ❌")
    q = one("SELECT * FROM questions WHERE id=?", qid)
    if q:
        correct = json.loads(q["options"])[0]
        result = "✅ To'g'ri!" if right else f"❌ Xato. To'g'ri javob: <b>{escape(correct)}</b>"
        note = f"\n💡 {escape(q['note'])}" if q["note"] else ""
        try:
            await c.message.edit_text(
                f"<b>{escape(q['text'])}</b>\n\n{result}{note}",
                reply_markup=ikb([("⚠️ Savolda xato bor", f"rep:{qid}")]))
        except TelegramBadRequest:
            pass
    if d["pos"] < len(d["ids"]):
        await ask(c.message, state)
        return
    await state.clear()
    if d["lesson"]:
        run("INSERT OR IGNORE INTO done VALUES(?,?)", c.from_user.id, d["lesson"])
    run("INSERT OR IGNORE INTO days VALUES(?,?)", c.from_user.id, today())
    total = len(d["ids"])
    mood = ("🏅 A'lo!" if d["score"] == total else
            "👍 Yaxshi!" if d["score"] * 2 >= total else "📖 Darsni yana bir o'qib chiqing.")
    await c.message.answer(f"Test tugadi: <b>{d['score']}/{total}</b>\n{mood}\n"
                           f"Yangi ball: +{d['earned']}\n"
                           f"🔥 Seriya: {streak(c.from_user.id)} kun", reply_markup=MENU)
    if d["duel"]:
        await finish_duel(c, d["duel"], d["score"])


@router.callback_query(F.data.startswith("rep:"))
async def report(c: CallbackQuery):
    qid = int(c.data.split(":")[1])
    new = run("INSERT OR IGNORE INTO reports VALUES(?,?)", c.from_user.id, qid).rowcount
    await c.answer("Rahmat! Tekshirib chiqamiz.", show_alert=True)
    q = one("SELECT q.*, l.title FROM questions q JOIN lessons l ON l.id=q.lesson_id "
            "WHERE q.id=?", qid)
    if not (new and q and ADMIN_ID):
        return
    options = "\n".join(("✅ " if i == 0 else "▫️ ") + escape(o)
                        for i, o in enumerate(json.loads(q["options"])))
    try:
        await c.bot.send_message(
            ADMIN_ID, f"⚠️ Savolda xato bor deyishdi\n{escape(q['title'])}\n\n"
            f"<b>{escape(q['text'])}</b>\n{options}\n💡 {escape(q['note'] or '-')}",
            reply_markup=ikb([("🗑 Savolni o'chirish", f"adm:dq:{qid}")]))
    except TelegramAPIError:
        logging.warning("Adminga xabar yetmadi")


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
    did = run("INSERT INTO duels(code,lesson_id,a) VALUES(?,?,?)",
              code, lid, c.from_user.id).lastrowid
    me = await c.bot.me()
    await c.message.answer("⚔️ Bu havolani do'stingizga yuboring:\n"
                           f"https://t.me/{me.username}?start=d_{code}\n\n"
                           "Siz esa hozir boshlaysiz:")
    await begin_quiz(c.message, state, lid, did)


async def join_duel(m: Message, code, state: FSMContext):
    duel = one("SELECT * FROM duels WHERE code=?", code)
    if not duel or not get_lesson(duel["lesson_id"]):
        await m.answer("Bellashuv topilmadi.", reply_markup=MENU)
        return
    uid = m.from_user.id
    if uid != duel["a"]:
        run("UPDATE duels SET b=? WHERE id=? AND b IS NULL", uid, duel["id"])
        duel = one("SELECT * FROM duels WHERE id=?", duel["id"])
        if duel["b"] != uid:
            await m.answer("Bu bellashuvda ikkinchi o'yinchi bor.", reply_markup=MENU)
            return
    if duel["a_score" if uid == duel["a"] else "b_score"] is not None:
        await m.answer("Siz bu bellashuvda qatnashib bo'lgansiz.", reply_markup=MENU)
        return
    lesson = get_lesson(duel["lesson_id"])
    await m.answer(f"⚔️ Bellashuv: <b>{escape(lesson['subject'])}, "
                   f"{escape(lesson['title'])}</b>", reply_markup=MENU)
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


# ---------- Reyting va profil ----------
@router.message(F.text == "🏆 Reyting")
async def rating(m: Message, state: FSMContext):
    await state.clear()
    save_user(m.from_user)
    top = week_top(week_start(), 1 << 40, 10)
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
            f"Tugatilgan darslar: {n}\nJami ball: {pts}\n🔥 Seriya: {streak(uid)} kun\n"
            f"Kunlik dars: {'yoqilgan' if u['daily'] else 'o`chirilgan'}")
    return text, ikb([("🎓 Sertifikat", "cert")], [("Darajani o'zgartirish", "chlvl")],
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


# ---------- Sertifikat ----------
class Cert(StatesGroup):
    name = State()


def cert_stats(uid):
    u = one("SELECT * FROM users WHERE id=?", uid)
    done = rows("SELECT l.id FROM done d JOIN lessons l ON l.id=d.lesson_id "
                "WHERE d.user_id=? AND l.level=?", uid, u["level"])
    total = right = 0
    for r in done:
        total += one("SELECT COUNT(*) n FROM questions WHERE lesson_id=?", r["id"])["n"]
        right += one("SELECT COUNT(*) n FROM points p JOIN questions q ON q.id=p.question_id "
                     "WHERE p.user_id=? AND q.lesson_id=?", uid, r["id"])["n"]
    return u, len(done), round(100 * right / total) if total else 0, right * POINTS


@router.callback_query(F.data == "cert")
async def cert_ask(c: CallbackQuery, state: FSMContext):
    save_user(c.from_user)
    await c.answer()
    _, lessons, percent, _ = cert_stats(c.from_user.id)
    if lessons < CERT_LESSONS or percent < CERT_PERCENT:
        await c.message.answer(
            f"🎓 Sertifikat uchun darajangizda kamida {CERT_LESSONS} ta dars tugating va "
            f"savollarning {CERT_PERCENT}% iga to'g'ri javob bering.\n\n"
            f"Hozir: {lessons} ta dars, {percent}%.")
        return
    await state.set_state(Cert.name)
    await c.message.answer("Sertifikatga yoziladigan ism va familiyangizni yuboring:")


@router.message(Cert.name, F.text, ~F.text.startswith("/"))
async def cert_make(m: Message, state: FSMContext):
    name = " ".join(m.text.split())
    if not 3 <= len(name) <= 40:
        await m.answer("Ism 3 tadan 40 tagacha belgi bo'lsin.")
        return
    await state.clear()
    u, lessons, percent, pts = cert_stats(m.from_user.id)
    me = await m.bot.me()
    png = await asyncio.to_thread(
        rasmlar.certificate, name, LEVELS[u["level"]], lessons, percent, pts,
        datetime.now(TZ).strftime("%d.%m.%Y"), me.username)
    await m.answer_document(BufferedInputFile(png, "sertifikat.png"),
                            caption="🎓 Tabriklaymiz! Bu esdalik sertifikati, rasmiy hujjat emas.")


# ---------- AI ustoz ----------
class Ask(StatesGroup):
    question = State()


AI_SYSTEM = (
    "Sen O'zbekistondagi maktab o'quvchilari uchun Telegram to'garak botidagi ustozsan. "
    "O'quvchi darajasi: {level}. O'zbek tilida, lotin alifbosida, sodda va qisqa (150 so'zgacha) "
    "javob ber. Yechimni qadamlab tushuntir, faqat tayyor javob berma. Markdown ishlatma. "
    "Faqat maktab fanlari bo'yicha yordam ber, boshqa mavzuda muloyim rad etib, darsga qaytar. "
    "Foydalanuvchilar bolalar bo'lishi mumkin: yoshga mos bo'l, shaxsiy ma'lumot so'rama. "
    "Bola xavf ostida yoki qattiq qayg'uda bo'lsa, ishongan kattaga aytishni maslahat ber. "
    "Ishonching bo'lmasa, buni ochiq ayt.")


async def ask_ai(question, level):
    timeout = aiohttp.ClientTimeout(total=60)
    async with aiohttp.ClientSession(timeout=timeout, trust_env=True) as http:
        async with http.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": AI_KEY, "anthropic-version": "2023-06-01"},
                json={"model": AI_MODEL, "max_tokens": 4000,
                      "system": AI_SYSTEM.format(level=level),
                      "messages": [{"role": "user", "content": question}]}) as r:
            if r.status != 200:
                raise RuntimeError(f"AI xatosi {r.status}: {(await r.text())[:300]}")
            data = await r.json()
    text = "".join(b.get("text", "") for b in data["content"] if b["type"] == "text").strip()
    if not text:
        raise RuntimeError("AI bo'sh javob qaytardi")
    return text


@router.message(F.text == "🤖 AI ustoz")
async def ai_start(m: Message, state: FSMContext):
    await state.clear()
    save_user(m.from_user)
    if not AI_KEY:
        await m.answer("AI ustoz hozircha yoqilmagan.", reply_markup=MENU)
        return
    await state.set_state(Ask.question)
    await m.answer("🤖 Fan bo'yicha savolingizni yozing.\n"
                   f"Kuniga {AI_USER_LIMIT} ta savol. AI xato qilishi mumkin, muhim javobni "
                   "darslikdan tekshiring. Shaxsiy ma'lumot yozmang.")


@router.message(Ask.question, F.text, ~F.text.startswith("/"))
async def ai_answer(m: Message):
    if len(m.text) > 1000:
        await m.answer("Savol uzun, 1000 belgigacha qisqartiring.")
        return
    uid, day = m.from_user.id, today()
    used = one("SELECT COALESCE(SUM(n),0) t, COALESCE(SUM(CASE WHEN user_id=? THEN n END),0) u "
               "FROM ai_use WHERE day=?", uid, day)
    if used["u"] >= AI_USER_LIMIT or used["t"] >= AI_TOTAL_LIMIT:
        await m.answer("Bugungi savollar limiti tugadi. Ertaga davom etamiz!")
        return
    # Limit so'rovdan oldin yoziladi: bir vaqtda ko'p savol yuborib aylanib o'tilmaydi.
    run("INSERT INTO ai_use VALUES(?,?,1) ON CONFLICT(user_id,day) DO UPDATE SET n=n+1", uid, day)
    wait = await m.answer("O'ylayapman... ⏳")
    level = LEVELS.get(save_user(m.from_user)["level"], "noma'lum")
    try:
        text = escape((await ask_ai(m.text, level))[:3000])
    except Exception:
        logging.exception("AI ustoz javob bermadi")
        run("UPDATE ai_use SET n=n-1 WHERE user_id=? AND day=?", uid, day)
        text = "Hozir javob bera olmadim. Birozdan keyin qayta urinib ko'ring."
    await wait.edit_text(text)


# ---------- Admin ----------
class Adm(StatesGroup):
    subject = State()
    title = State()
    body = State()
    question = State()
    broadcast = State()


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


@admin.message(Command("admin"))
async def adm_menu(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("⚙️ Admin panel", reply_markup=ikb(
        [("➕ Fan", "adm:sub"), ("➕ Dars", "adm:les")],
        [("➕ Savol", "adm:pick:q"), ("🗑 Darsni o'chirish", "adm:pick:x")],
        [("📢 Hammaga xabar", "adm:bc"), ("📊 Statistika", "adm:stat")],
        [("🖼 QR plakat", "adm:qr"), ("💾 Zaxira nusxa", "adm:bak")]))


@admin.callback_query(F.data == "adm:qr")
async def adm_qr(c: CallbackQuery):
    await c.answer()
    png = await asyncio.to_thread(rasmlar.poster, (await c.bot.me()).username)
    await c.message.answer_document(BufferedInputFile(png, "qr_plakat.png"),
                                    caption="A4 qog'ozga chiqarib, do'konga osing.")


@admin.callback_query(F.data == "adm:bak")
async def adm_backup(c: CallbackQuery):
    await c.answer()
    await c.message.answer_document(BufferedInputFile(db.serialize(), f"togarak_{today()}.db"),
                                    caption="Zaxira nusxa. Hech kimga yubormang.")


@admin.callback_query(F.data == "adm:bc")
async def adm_bc(c: CallbackQuery, state: FSMContext):
    await c.answer()
    await state.set_state(Adm.broadcast)
    await c.message.answer("Hammaga yuboriladigan xabarni yuboring (matn, rasm yoki video):")


@admin.message(Adm.broadcast, ~F.text.startswith("/"))
async def adm_bc_preview(m: Message, state: FSMContext):
    await state.update_data(mid=m.message_id)
    n = one("SELECT COUNT(*) n FROM users")["n"]
    await m.reply(f"Shu xabar {n} kishiga yuborilsinmi?", reply_markup=ikb(
        [("Ha, yuborish", f"adm:send:{m.message_id}"), ("Bekor qilish", "adm:no")]))


@admin.callback_query(F.data == "adm:no")
async def adm_no(c: CallbackQuery, state: FSMContext):
    await state.clear()
    await c.answer("Bekor qilindi")
    await c.message.edit_text("Bekor qilindi.")


@admin.callback_query(F.data.startswith("adm:send:"))
async def adm_bc_send(c: CallbackQuery, state: FSMContext):
    mid = int(c.data.split(":")[2])
    if (await state.get_data()).get("mid") != mid:
        await c.answer("Bu xabar yuborilgan yoki eskirgan.", show_alert=True)
        return
    await state.clear()
    await c.answer("Yuborilmoqda")
    await c.message.edit_text("Yuborilmoqda... ⏳")
    ok = 0
    users = rows("SELECT id FROM users")
    for u in users:
        for _ in range(2):
            try:
                await c.bot.copy_message(u["id"], c.message.chat.id, mid)
                ok += 1
                break
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after + 1)
            except TelegramAPIError:
                break
        await asyncio.sleep(0.05)
    await c.message.answer(f"📢 Yuborildi: {ok}/{len(users)}")


@admin.callback_query(F.data.startswith("adm:dq:"))
async def adm_del_question(c: CallbackQuery):
    await c.answer()
    await c.message.edit_reply_markup(reply_markup=ikb(
        [("Ha, o'chirilsin", f"adm:dy:{c.data.split(':')[2]}")]))


@admin.callback_query(F.data.startswith("adm:dy:"))
async def adm_del_question_yes(c: CallbackQuery):
    run("DELETE FROM questions WHERE id=?", int(c.data.split(":")[2]))
    await c.answer("O'chirildi")
    await c.message.edit_text("Savol o'chirildi 🗑")


@admin.callback_query(F.data == "adm:stat")
async def adm_stat(c: CallbackQuery):
    await c.answer()
    n = [one(f"SELECT COUNT(*) n FROM {t}")["n"] for t in ("users", "lessons", "questions")]
    week = one("SELECT COUNT(DISTINCT user_id) n FROM points WHERE ts>=?", week_start())["n"]
    await c.message.answer(f"📊 Foydalanuvchilar: {n[0]}\nBu hafta ball olganlar: {week}\n"
                           f"Darslar: {n[1]}\nSavollar: {n[2]}")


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
        await m.answer("Pastdagi tugmalardan birini tanlang 👇", reply_markup=MENU)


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
        text, kb = lesson_view(get_lesson(nxt["id"]))
        for _ in range(2):
            try:
                await bot.send_message(u["id"], "☀️ Bugungi dars\n\n" + text, reply_markup=kb)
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


async def send_winners(bot: Bot):
    """Dushanba kuni o'tgan hafta g'oliblarini e'lon qiladi."""
    end = week_start()
    top = week_top(end - 7 * 86400, end, 3)
    if not top:
        return
    text = "🏆 O'tgan hafta g'oliblari\n\n" + "\n".join(
        f"{'🥇🥈🥉'[i]} {escape(u['name'])}: {u['s']} ball" for i, u in enumerate(top))
    for uid in {u["id"] for u in top} | ({ADMIN_ID} if ADMIN_ID else set()):
        try:
            await bot.send_message(uid, text)
        except TelegramAPIError:
            logging.warning("G'oliblar xabari yetmadi: %s", uid)


async def daily_loop(bot: Bot):
    while True:
        try:
            now = datetime.now(TZ)
            last = one("SELECT v FROM meta WHERE k='daily'")
            if now.hour == DAILY_HOUR and (not last or last["v"] != today()):
                run("INSERT OR REPLACE INTO meta VALUES('daily',?)", today())
                if now.weekday() == 0:
                    await send_winners(bot)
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
