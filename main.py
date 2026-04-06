import base64, zlib, marshal, os, json, asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("8791220853:AAHvcHOOJuENyWBMmiYAM30ooig8xRv2uZc")
ADMIN_ID = 8250115049  # 👈 apna Telegram ID daal

DB_FILE = "users.json"

# ================= DATABASE =================

def load_users():
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_user(user_id):
    users = load_users()
    if user_id not in users:
        users.append(user_id)
        with open(DB_FILE, "w") as f:
            json.dump(users, f)

# ================= ENCODE =================

def multi_encode(text):
    try:
        b64 = base64.b64encode(text.encode())
        comp = zlib.compress(b64)
        marsh = marshal.dumps(comp)
        return marsh.hex()
    except:
        return "❌ Encoding Error"

# ================= DECODE =================

def auto_decode(data):
    try:
        raw = bytes.fromhex(data)
        step1 = marshal.loads(raw)
        step2 = zlib.decompress(step1)
        step3 = base64.b64decode(step2).decode()
        return step3
    except:
        return "❌ Decode Failed"

# ================= OBFUSCATOR =================

def make_runner(encoded):
    return f'''
# ☠️ TOXIC OBFUSCATED FILE ☠️
import marshal,zlib,base64
data = "{encoded}"
exec(base64.b64decode(zlib.decompress(marshal.loads(bytes.fromhex(data)))))
'''

# ================= UI =================

def ui(text):
    return f"""
╔══════════════════════════════╗
 ☠️ TOXIC ENCODER V5 ☠️
╚══════════════════════════════╝

📦 INPUT:
{text[:80]}

⚡ SELECT MODE
"""

# ================= START =================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    save_user(user_id)

    await update.message.reply_text("""
☠️ TOXIC ENCODER V5 ☠️

🔥 Features:
✔ Encode / Decode
✔ File Obfuscation
✔ Admin System

💬 Send text or .py file
""")

# ================= TEXT =================

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    save_user(user_id)

    text = update.message.text

    kb = [
        [InlineKeyboardButton("🔥 ENCODE", callback_data=f"enc|{text}")],
        [InlineKeyboardButton("🔓 DECODE", callback_data=f"dec|{text}")]
    ]

    await update.message.reply_text(ui(text), reply_markup=InlineKeyboardMarkup(kb))

# ================= FILE =================

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    save_user(user_id)

    doc = update.message.document

    if not doc.file_name.endswith(".py"):
        await update.message.reply_text("❌ Only .py allowed")
        return

    file = await doc.get_file()
    await file.download_to_drive("input.py")

    with open("input.py", "r", encoding="utf-8") as f:
        content = f.read()

    encoded = multi_encode(content)
    runner = make_runner(encoded)

    with open("obfuscated.py", "w", encoding="utf-8") as f:
        f.write(runner)

    await update.message.reply_document(open("obfuscated.py", "rb"))

# ================= BUTTON =================

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    mode, text = q.data.split("|", 1)

    if mode == "enc":
        result = multi_encode(text)
        msg = f"""
☠️ ENCODE SUCCESS ☠️

🔐 TYPE: MULTI LAYER

{result[:4000]}
"""
    elif mode == "dec":
        result = auto_decode(text)
        msg = f"""
🔓 DECODE RESULT:

{result[:4000]}
"""
    else:
        msg = "❌ Error"

    await q.edit_message_text(msg)

# ================= ADMIN PANEL =================

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    users = load_users()
    total = len(users)

    await update.message.reply_text(f"""
╔════════════════════╗
 ☠️ ADMIN PANEL ☠️
╚════════════════════╝

👥 USERS: {total}

/users
/broadcast <msg>
""")

# ================= USERS LIST =================

async def users_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    users = load_users()
    text = "\n".join(map(str, users[:50]))

    await update.message.reply_text(f"Users:\n{text}")

# ================= BROADCAST =================

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    if not context.args:
        await update.message.reply_text("Usage: /broadcast hello")
        return

    msg = " ".join(context.args)
    users = load_users()

    success, failed = 0, 0

    for user in users:
        try:
            await context.bot.send_message(chat_id=user, text=msg)
            success += 1
            await asyncio.sleep(0.1)
        except:
            failed += 1

    await update.message.reply_text(f"""
📢 Broadcast Done

✅ Success: {success}
❌ Failed: {failed}
""")

# ================= MAIN =================

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("admin", admin))
app.add_handler(CommandHandler("users", users_cmd))
app.add_handler(CommandHandler("broadcast", broadcast))

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
app.add_handler(CallbackQueryHandler(button))

app.run_polling()