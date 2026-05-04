import json
import os
import random
import asyncio
from datetime import datetime

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ===== CONFIG =====
TOKEN = os.getenv("TOKEN") or "YOUR_TELEGRAM_BOT_TOKEN"

OWNER_ID = 6823162092
GROUP_ID = -1002586991912

DEVELOPER_TEXT = "👨‍💻 Developer"
DEVELOPER_URL = "https://t.me/saifhacker333"

CHANNEL_TEXT = "📢 Channel"
CHANNEL_URL = "https://t.me/RAHMANXOTP"

GROUP_FILE = "groups.json"

# ===== LOAD GROUPS =====
if os.path.exists(GROUP_FILE):
    with open(GROUP_FILE, "r") as f:
        daftar_grup = json.load(f)
else:
    daftar_grup = []
    with open(GROUP_FILE, "w") as f:
        json.dump([], f)

# ===== GLOBAL =====
is_processing = False
delay_otp = 20
sensor_nomor = False

# ===== OTP =====
def generate_otp():
    return str(random.randint(100000, 999999))

# ===== VIP MESSAGE =====
def generate_message(number, otp):
    if sensor_nomor and len(number) > 7:
        number = number[:4] + "•••••" + number[-3:]

    return f"""
╔══════════════════════╗
🔥 *VIP OTP ALERT* 🔥
╚══════════════════════╝

🌍 *Country:* USA 🇺🇸
📱 *Service:* WhatsApp

📞 *Number:* `{number}`
🔑 *OTP Code:* `{otp}`

⏰ *Time:* `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`

━━━━━━━━━━━━━━━━━━━
⚠️ *Do not share this code with anyone*
━━━━━━━━━━━━━━━━━━━
"""

# ===== SEND =====
async def send_to_groups(app, message):
    buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(DEVELOPER_TEXT, url=DEVELOPER_URL),
            InlineKeyboardButton(CHANNEL_TEXT, url=CHANNEL_URL),
        ]
    ])

    try:
        await app.bot.send_message(GROUP_ID, message, parse_mode="Markdown", reply_markup=buttons)
    except Exception as e:
        print("Error main group:", e)

    for gid in daftar_grup:
        try:
            await app.bot.send_message(gid, message, parse_mode="Markdown", reply_markup=buttons)
        except Exception as e:
            print(f"Error group {gid}:", e)

# ===== COMMANDS =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("📢 Join Channel", url=CHANNEL_URL),
            InlineKeyboardButton("👨‍💻 Developer", url=DEVELOPER_URL),
        ],
        [
            InlineKeyboardButton("✅ Verify Access", callback_data="verify")
        ]
    ]

    await update.message.reply_text(
        "🔥 *VIP WhatsApp OTP Bot Activated* 🔥",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer("Access Granted ✅")

async def add_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return

    try:
        gid = int(context.args[0])
        if gid not in daftar_grup:
            daftar_grup.append(gid)
            with open(GROUP_FILE, "w") as f:
                json.dump(daftar_grup, f)
            await update.message.reply_text("✅ Group Added Successfully")
        else:
            await update.message.reply_text("⚠️ Already Added")
    except:
        await update.message.reply_text("Usage: /addidgrup ID")

async def del_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return

    try:
        gid = int(context.args[0])
        if gid in daftar_grup:
            daftar_grup.remove(gid)
            with open(GROUP_FILE, "w") as f:
                json.dump(daftar_grup, f)
            await update.message.reply_text("❌ Group Removed")
    except:
        await update.message.reply_text("Usage: /delidgrup ID")

async def list_groups(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return

    await update.message.reply_text(f"📊 Groups:\n{daftar_grup}")

async def set_delay(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global delay_otp
    if update.effective_user.id != OWNER_ID:
        return

    delay_otp = int(context.args[0])
    await update.message.reply_text(f"⏱ Delay Set: {delay_otp}s")

async def set_sensor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global sensor_nomor
    if update.effective_user.id != OWNER_ID:
        return

    sensor_nomor = context.args[0].lower() == "on"
    await update.message.reply_text(f"📱 Number Hide: {sensor_nomor}")

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return

    await update.message.reply_text(
        f"""
📊 *BOT STATUS*

⚙️ Processing: `{is_processing}`
⏱ Delay: `{delay_otp}s`
📱 Sensor: `{sensor_nomor}`
👥 Groups: `{len(daftar_grup)}`
""",
        parse_mode="Markdown"
    )

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🏓 Pong VIP 🚀")

# ===== FILE HANDLER =====
async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global is_processing

    if update.effective_user.id != OWNER_ID:
        return

    file = await update.message.document.get_file()
    os.makedirs("downloads", exist_ok=True)
    path = f"downloads/{update.message.document.file_name}"

    await file.download_to_drive(path)

    with open(path, "r") as f:
        lines = [l.strip() for l in f if l.strip()]

    numbers = [line.split("-")[0] for line in lines]

    if not is_processing:
        is_processing = True

        for number in numbers:
            otp = generate_otp()
            msg = generate_message(number, otp)
            await send_to_groups(context.application, msg)
            await asyncio.sleep(delay_otp)

        is_processing = False

# ===== RUN =====
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("addidgrup", add_group))
app.add_handler(CommandHandler("delidgrup", del_group))
app.add_handler(CommandHandler("listgroups", list_groups))
app.add_handler(CommandHandler("setdelay", set_delay))
app.add_handler(CommandHandler("setsensornomor", set_sensor))
app.add_handler(CommandHandler("status", status))
app.add_handler(CommandHandler("ping", ping))

app.add_handler(CallbackQueryHandler(verify))
app.add_handler(MessageHandler(filters.Document.ALL, handle_file))

print("🔥 VIP Bot Running...")
app.run_polling()