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
    CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
    """)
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
    [KeyboardButton(text="📚 Fanlar")],
    [KeyboardButton(text="🏆 Reyting"), KeyboardButton(text="👤 Profil")]])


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
async def begin_quiz(m: Message, state: FSMContext, lesson_id, duel=None):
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
    run("INSERT OR IGNORE INTO done VALUES(?,?)", c.from_user.id, d["lesson"])
    total = len(d["ids"])
    mood = ("🏅 A'lo!" if d["score"] == total else
            "👍 Yaxshi!" if d["score"] * 2 >= total else "📖 Darsni yana bir o'qib chiqing.")
    await c.message.answer(f"Test tugadi: <b>{d['score']}/{total}</b>\n{mood}\n"
                           f"Yangi ball: +{d['earned']}", reply_markup=MENU)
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
            f"Tugatilgan darslar: {n}\nJami ball: {pts}\n"
            f"Kunlik dars: {'yoqilgan' if u['daily'] else 'o`chirilgan'}")
    return text, ikb([("Darajani o'zgartirish", "chlvl")],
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


@admin.message(Command("admin"))
async def adm_menu(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("⚙️ Admin panel", reply_markup=ikb(
        [("➕ Fan", "adm:sub"), ("➕ Dars", "adm:les")],
        [("➕ Savol", "adm:pick:q"), ("🗑 Darsni o'chirish", "adm:pick:x")],
        [("📊 Statistika", "adm:stat")]))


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
