import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ChatPermissions
import json
import os
import sqlite3
import time
import re
import threading

TOKEN = "8726746856:AAFsZRHzhLJ7MwXPQq4kXH-kjiTAUeYm86Y"
OWNER_ID = 5537048807  # Apna Telegram ID
OWNER_USERNAME = "ix_mrdeath"  # Without @

bot = telebot.TeleBot(TOKEN)

CHANNEL_LINK = "https://t.me/ix_mrdeath"
SUPPORT_LINK = "https://t.me/+DNq_io9I-5c5OTU9"

# ================= DATABASE =================
conn = sqlite3.connect("data.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS warnings (
    user_id INTEGER,
    chat_id INTEGER,
    count INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS approved (
    user_id INTEGER,
    chat_id INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY,
    username TEXT UNIQUE
)
""")
conn.commit()
# ================= USER SAVE SYSTEM =================
def save_chat(chat_id):
    if not os.path.exists("users.json"):
        with open("users.json", "w") as f:
            json.dump([], f)

    with open("users.json", "r") as f:
        chats = json.load(f)

    if chat_id not in chats:
        chats.append(chat_id)
        with open("users.json", "w") as f:
            json.dump(chats, f)

# ================= SETTINGS =================
bad_words = ["mc", "bc", "madarchod", "bhosdike", "chutiya", "bkl", "jaatu", "bhenchod", "miya", "chod", "loda", "mkc", "chut", "link", "fuck", "nude", "sex", "porn", "ramdi", "randi", "betichod","fuck",
    "fucking",
    "bitch",
    "asshole",
    "bastard",
    "motherf",
    "mf",
    "bsdk",
    "mc",
    "bc","dm",

    # Hindi short forms
    "madar",
    "behen",
    "chutiya",
    "harami",
    "kamina",
    "kutte",
    "gandu",

    # Spam / toxic words
    "nude",
    "porn",
    "sex",
    "randi",
    "lund",
    "sale",
    "sala",
   "miya",
    "tmkc",
    "tmkl",
    "mkc",
    "rkb",
   "tkmb"
 ]
MAX_WARNINGS = 3
MUTE_TIME = 600

# ================= START COMMAND =================
@bot.message_handler(commands=['start'])
def start(message):

    save_chat(message.chat.id)

    if message.chat.type == "private":

        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("📢ᴜᴘᴅᴀᴛᴇ", url=CHANNEL_LINK),
            InlineKeyboardButton("🚀sᴜᴘᴘᴏʀᴛ", url=SUPPORT_LINK)
        )
        markup.add(
            InlineKeyboardButton("⚡️ᴏᴡɴᴇʀ", url=f"https://t.me/{OWNER_USERNAME}")
        )

        caption = f"""
👋 ʜᴇʟʟᴏ {message.from_user.first_name}

🚨 ɪ ᴀᴍ ᴀɴ ᴀʙᴜsᴇ ᴘʀᴏᴛᴇᴄᴛɪᴏɴ ʙᴏᴛ.

⚡ ɪ ᴅᴇʟᴇᴛᴇ ʙᴀᴅ ᴡᴏʀᴅs ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ.
🛡 ɪ ᴘʀᴏᴛᴇᴄᴛ ʏᴏᴜʀ ɢʀᴏᴜᴘ ғʀᴏᴍ ᴀʙᴜsᴇ.

⭐ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ
⭐ ɢɪᴠᴇ ᴀᴅᴍɪɴ + ᴅᴇʟᴇᴛᴇ ᴘᴇʀᴍɪssɪᴏɴ

📢 ᴊᴏɪɴ ᴛʜᴇ sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ ғᴏʀ ᴜᴘᴅᴀᴛᴇs.
"""

        bot.send_photo(
            message.chat.id,
            photo="https://i.ibb.co/TzQCNYz/IMG-20260313-083604.png",
            caption=caption,
            reply_markup=markup
        )

    else:
        bot.reply_to(
            message,
            "✅ ᴀʙᴜsᴇ ʙᴏᴛ ᴀᴄᴛɪᴠᴀᴛᴇᴅ!\nɢɪᴠᴇ ᴍᴇ ᴀᴅᴍɪɴ + ᴅᴇʟᴇᴛᴇ ᴘᴇʀᴍɪssɪᴏɴ."
        )

# ================= APPROVE =================
@bot.message_handler(commands=['approve'])
def approve_user(message):

    chat_id = message.chat.id
    sender_id = message.from_user.id

    member = bot.get_chat_member(chat_id, sender_id)

    if member.status not in ["administrator", "creator"]:
        bot.reply_to(message, "❌ ʏᴏᴜ ᴍᴜsᴛ ʙᴇ ᴀɴ ᴀᴅᴍɪɴ.")
        return

    # ===== GET USER =====
    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id

    else:
        try:
            arg = message.text.split()[1]

            if arg.startswith("@"):
                username = arg.replace("@", "").lower()

                cursor.execute(
                    "SELECT user_id FROM users WHERE username=?",
                    (username,)
                )
                data = cursor.fetchone()

                if not data:
                    bot.reply_to(message,
"❌ ᴜꜱᴇʀ ɴᴏᴛ ꜰᴏᴜɴᴅ\n➤ ᴜꜱᴇ ɪᴅ / ʀᴇᴘʟʏ")
                    return

                user_id = data[0]

            else:
                user_id = int(arg)

        except:
            bot.reply_to(message, "❌ ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ ᴛᴏ ᴀᴘᴘʀᴏᴠᴇ.")
            return

    # ===== CHECK =====
    cursor.execute(
        "SELECT * FROM approved WHERE user_id=? AND chat_id=?",
        (user_id, chat_id)
    )

    if cursor.fetchone():
        bot.reply_to(message, "⚠️ ᴀʟʀᴇᴀᴅʏ ᴀᴘᴘʀᴏᴠᴇᴅ.")
        return

    cursor.execute(
        "INSERT INTO approved VALUES (?, ?)",
        (user_id, chat_id)
    )
    conn.commit()

    bot.reply_to(message, f"✅ ᴜꜱᴇʀ {user_id} ᴀᴘᴘʀᴏᴠᴇᴅ.")

# ================= UNAPPROVE =================
@bot.message_handler(commands=['unapprove'])
def unapprove_user(message):

    chat_id = message.chat.id
    sender_id = message.from_user.id

    member = bot.get_chat_member(chat_id, sender_id)

    if member.status not in ["administrator", "creator"]:
        bot.reply_to(message, "❌ ʏᴏᴜ ᴍᴜsᴛ ʙᴇ ᴀɴ ᴀᴅᴍɪɴ.")
        return

    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id

    else:
        try:
            arg = message.text.split()[1]

            if arg.startswith("@"):
                username = arg.replace("@", "").lower()

                cursor.execute(
                    "SELECT user_id FROM users WHERE username=?",
                    (username,)
                )
                data = cursor.fetchone()

                if not data:
                    bot.reply_to(message,
"❌ ᴜꜱᴇʀ ɴᴏᴛ ꜰᴏᴜɴᴅ\n➤ ꜱᴇɴᴅ 1 ᴍᴇꜱꜱᴀɢᴇ\n➤ ᴜꜱᴇ ɪᴅ / ʀᴇᴘʟʏ")
                    return

                user_id = data[0]

            else:
                user_id = int(arg)

        except:
            bot.reply_to(message, "❌ ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ ᴛᴏ ᴜɴᴀᴘᴘʀᴏᴠᴇ.")
            return

    cursor.execute(
        "SELECT * FROM approved WHERE user_id=? AND chat_id=?",
        (user_id, chat_id)
    )

    if not cursor.fetchone():
        bot.reply_to(message, "⚠️ ɴᴏᴛ ᴀᴘᴘʀᴏᴠᴇᴅ.")
        return

    cursor.execute(
        "DELETE FROM approved WHERE user_id=? AND chat_id=?",
        (user_id, chat_id)
    )
    conn.commit()

    bot.reply_to(message, f"❌ ᴜꜱᴇʀ {user_id} ᴜɴᴀᴘᴘʀᴏᴠᴇᴅ.")

# ================= BROADCAST =================
@bot.message_handler(commands=['broadcast'])
def broadcast(message):

    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "❌ ɴᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ")
        return

    if message.reply_to_message and message.reply_to_message.text:
        msg = message.reply_to_message.text
    else:
        msg = message.text.replace("/broadcast", "").strip()

    if not msg:
        bot.reply_to(message, "❌ ɢɪᴠᴇ ᴍᴇssᴀɢᴇ ᴛᴏ ʙʀᴏᴀᴅᴄᴀsᴛ.")
        return

    if not os.path.exists("users.json"):
        bot.reply_to(message, "❌ No users found.")
        return

    with open("users.json", "r") as f:
        chats = json.load(f)

    sent = 0
    groups = 0
    users = 0
    failed = 0

    for chat in chats:
        try:
            chat_info = bot.get_chat(chat)

            bot.send_message(chat, f"{msg}")

            sent += 1

            if chat_info.type in ["group", "supergroup"]:
                groups += 1
            elif chat_info.type == "private":
                users += 1

        except:
            failed += 1

    bot.reply_to(
        message,
        f"""
📢 ʙʀᴏᴀᴅᴄᴀsᴛ sᴛᴀᴛs

✅ sᴇɴᴛ: {sent}
👥 ɢʀᴏᴜᴘs: {groups}
👤 ᴅᴍ: {users}
❌ ғᴀɪʟᴇᴅ: {failed}
"""
    )

@bot.message_handler(commands=['stats'])
def stats(message):

    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "❌ ɴᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ")
        return

    if not os.path.exists("users.json"):
        bot.reply_to(message, "❌ No data found.")
        return

    with open("users.json", "r") as f:
        chats = json.load(f)

    groups = 0
    users = 0
    group_names = []

    for chat in chats:
        try:
            chat_info = bot.get_chat(chat)

            if chat_info.type in ["group", "supergroup"]:
                groups += 1
                group_names.append(chat_info.title)

            elif chat_info.type == "private":
                users += 1

        except:
            pass

    text = f"""
📊 ʙᴏᴛ sᴛᴀᴛs

👥 ɢʀᴏᴜᴘs : {groups}
👤 ᴜsᴇʀs : {users}
📦 ᴛᴏᴛᴀʟ : {groups + users}

📋 ɢʀᴏᴜᴘ ʟɪsᴛ
"""

    for name in group_names[:20]:  # 20 groups limit
        text += f"\n• {name}"

    bot.reply_to(message, text)

@bot.message_handler(commands=['ping'])
def ping(message):
    start = time.time()
    msg = bot.reply_to(message, "🏓 ᴘɪɴɢɪɴɢ...")
    end = time.time()

    speed = round((end - start) * 1000, 2)

    bot.edit_message_text(
        f"🏓 ᴘᴏɴɢ!\n⚡ sᴘᴇᴇᴅ: {speed} ᴍs",
        msg.chat.id,
        msg.message_id
    )

# ===== BOT ADDED TO GROUP MESSAGE =====
@bot.message_handler(content_types=['new_chat_members'])
def bot_added(message):

    for member in message.new_chat_members:

        if member.id == bot.get_me().id:

            markup = InlineKeyboardMarkup()
            button = InlineKeyboardButton(
                "🚀 Click me",
                url="https://t.me/abuseprotectionxbot"
            )
            markup.add(button)

            text = f"""
🤖 ᴛʜᴀɴᴋs ꜰᴏʀ ᴀᴅᴅɪɴɢ ᴍᴇ ᴛᴏ *{message.chat.title}* !

🛡 ɪ ᴀᴍ ᴀɴ ᴀᴅᴠᴀɴᴄᴇᴅ ᴀʙᴜsᴇ ᴘʀᴏᴛᴇᴄᴛɪᴏɴ ʙᴏᴛ.

✨ ꜰᴇᴀᴛᴜʀᴇs:
• ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ ʙᴀᴅ ᴡᴏʀᴅs
• ᴡᴀʀɴɪɴɢ sʏsᴛᴇᴍ
• ᴀᴜᴛᴏ ᴍᴜᴛᴇ sʏsᴛᴇᴍ
• ᴀᴘᴘʀᴏᴠᴇ / ᴜɴᴀᴘᴘʀᴏᴠᴇ ᴜsᴇʀs

🚀 ʟᴇᴛ's ᴍᴀᴋᴇ ᴛʜɪs ɢʀᴏᴜᴘ ᴄʟᴇᴀɴ & sᴀꜰᴇ!
"""

            bot.send_message(
                message.chat.id,
                text,
                parse_mode="Markdown",
                reply_markup=markup
            )


# ================= ABUSE FILTER =================
@bot.message_handler(func=lambda message: True)
def abuse_filter(message):

    if message.chat.type not in ["group", "supergroup"]:
        return

    if not message.text:
        return

    user_id = message.from_user.id
    chat_id = message.chat.id
    user_name = message.from_user.first_name
    text = message.text.lower()

    # CHECK USER STATUS
    member = bot.get_chat_member(chat_id, user_id)

    # DATABASE CONNECTION
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()

    # ================= APPROVED USERS =================
    cursor.execute(
        "SELECT * FROM approved WHERE user_id=? AND chat_id=?",
        (user_id, chat_id)
    )

    if cursor.fetchone():
        conn.close()
        return

    # ===== BUTTONS =====
    markup = telebot.types.InlineKeyboardMarkup(row_width=2)

    channel_btn = telebot.types.InlineKeyboardButton(
        "📢 ᴄʜᴀɴɴᴇʟ",
        url="https://t.me/ix_mrdeath"
    )

    support_btn = telebot.types.InlineKeyboardButton(
        "🛠 ꜱᴜᴘᴘᴏʀᴛ",
        url="https://t.me/+DNq_io9I-5c5OTU9"
    )

    markup.add(channel_btn, support_btn)

    # ================= ADMIN ABUSE =================
    if member.status in ["administrator", "creator"]:

        for word in bad_words:
            if re.search(rf"\b{word}\b", text):

                try:
                    bot.delete_message(chat_id, message.message_id)
                except:
                    pass

                bot.send_message(
                    chat_id,
                    f"""
⚠️ ᴀʙᴜꜱᴇ ᴅᴇᴛᴇᴄᴛᴇᴅ
👤 ᴀᴅᴍɪɴ: [{message.from_user.first_name}]
❗ ᴀᴅᴍɪɴꜱ ᴘʟᴇᴀꜱᴇ ᴀᴠᴏɪᴅ ᴀʙᴜꜱɪᴠᴇ ʟᴀɴɢᴜᴀɢᴇ.
ᴋɪɴᴅʟʏ ᴍᴀɪɴᴛᴀɪɴ ᴀ ʀᴇꜱᴘᴇᴄᴛꜰᴜʟ ᴄʜᴀᴛ.
""",
                    parse_mode="Markdown",
                    reply_markup=markup
                )

                conn.close()
                return

    # ================= NORMAL USERS =================
    for word in bad_words:
        if re.search(rf"\b{word}\b", text):

            try:
                bot.delete_message(chat_id, message.message_id)
            except:
                conn.close()
                return

            cursor.execute(
                "SELECT count FROM warnings WHERE user_id=? AND chat_id=?",
                (user_id, chat_id)
            )

            data = cursor.fetchone()

            if data:
                warn = data[0] + 1
                cursor.execute(
                    "UPDATE warnings SET count=? WHERE user_id=? AND chat_id=?",
                    (warn, user_id, chat_id)
                )
            else:
                warn = 1
                cursor.execute(
                    "INSERT INTO warnings (user_id, chat_id, count) VALUES (?, ?, ?)",
                    (user_id, chat_id, warn)
                )

            conn.commit()

            # ================= MUTE CHECK =================
            if warn >= MAX_WARNINGS:

                bot_member = bot.get_chat_member(chat_id, bot.get_me().id)

                if not bot_member.can_restrict_members:

                    bot.send_message(
                        chat_id,
                        f"""
⚠️ ᴡᴀʀɴ ʟɪᴍɪᴛ ʀᴇᴀᴄʜᴇᴅ
👤 ᴜꜱᴇʀ: [{message.from_user.first_name}]
🚫 ʙᴏᴛ ᴄᴀɴɴᴏᴛ ᴍᴜᴛᴇ ᴜꜱᴇʀ.
ᴘʟᴇᴀꜱᴇ ɢɪᴠᴇ ᴍᴜᴛᴇ ᴘᴇʀᴍɪꜱꜱɪᴏɴ.
""",
                        parse_mode="Markdown",
                        reply_markup=markup
                    )

                    conn.close()
                    return

                try:

                    bot.restrict_chat_member(
                        chat_id,
                        user_id,
                        permissions=telebot.types.ChatPermissions(can_send_messages=False),
                        until_date=int(time.time()) + MUTE_TIME
                    )

                    bot.send_message(
                        chat_id,
                        f"""
🔇 ᴜꜱᴇʀ ᴍᴜᴛᴇᴅ
👤 ᴜꜱᴇʀ: [{message.from_user.first_name}]
⏳ ᴅᴜʀᴀᴛɪᴏɴ: 10 ᴍɪɴᴜᴛᴇꜱ
🚫 ʀᴇᴀꜱᴏɴ: ʀᴇᴘᴇᴀᴛᴇᴅ ᴀʙᴜꜱᴇ
""",
                        parse_mode="Markdown",
                        reply_markup=markup
                    )

                    cursor.execute(
                        "DELETE FROM warnings WHERE user_id=? AND chat_id=?",
                        (user_id, chat_id)
                    )

                    conn.commit()

                except:
                    pass

            else:

                bot.send_message(
                    chat_id,
                    f"""
⚠️ ᴡᴀʀɴɪɴɢ {warn}/3
👤 ᴜꜱᴇʀ: [{user_name}](tg://user?id={user_id})
🚫 ʀᴇᴀꜱᴏɴ: ᴀʙᴜꜱɪᴠᴇ ʟᴀɴɢᴜᴀɢᴇ
❗ 3 ᴡᴀʀɴɪɴɢꜱ = ᴀᴜᴛᴏ ᴍᴜᴛᴇ
""",
                    parse_mode="Markdown",
                    reply_markup=markup
                )

            conn.close()
            break

print("Bot Running...")
bot.infinity_polling(skip_pending=True)
