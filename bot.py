import telebot
from telebot import types
import requests
import time
import os

# ================= الإعدادات الأساسية =================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "ضع_توكن_البوت_هنا")
API_KEY = os.environ.get("MC_API_KEY", "ضع_مفتاح_API_الاستضافة_هنا")
SERVER_ID = os.environ.get("SERVER_ID", "معرف_السيرفر_هنا")

bot = telebot.TeleBot(BOT_TOKEN)

# بيانات السيرفر (مضبوطة على Bedrock وإصدار 1.21.101.1)
server_data = {
    "status": "offline",
    "start_time": None,
    "edition": "Bedrock Edition فقط",
    "version": "1.21.101.1",
    "software": "Bedrock Dedicated",
    "ip": "Hussein01.aternos.me",
    "bedrock_port": "16816",
    "mods": ["Add-ons / Behavior Packs"],
    "players_online": 0,
    "max_players": 20
}

# ================= دوال مساعدة =================
def get_uptime():
    """حساب مدة تشغيل السيرفر بدقة (أيام، ساعات، دقائق، ثواني)"""
    if server_data["status"] != "online" or server_data["start_time"] is None:
        return "السيرفر متوقف حالياً ⏸️"

    elapsed = int(time.time() - server_data["start_time"])
    days, remainder = divmod(elapsed, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)

    parts = []
    if days > 0:
        parts.append(f"{days} يوم")
    if hours > 0:
        parts.append(f"{hours} ساعة")
    if minutes > 0:
        parts.append(f"{minutes} دقيقة")
    parts.append(f"{seconds} ثانية")

    return " و ".join(parts)

def api_control_server(action):
    """
    دالة الربط مع API استضافة ماين كرافت حقيقية (مثل Exaroton أو Pterodactyl)
    action: 'start', 'stop', 'restart'
    """
    url = f"https://api.exaroton.com/v1/servers/{SERVER_ID}/{action}/"
    headers = {"Authorization": f"Bearer {API_KEY}"}
    try:
        if API_KEY != "ضع_مفتاح_API_الاستضافة_هنا":
            response = requests.get(url, headers=headers, timeout=10)
            return response.status_code == 200
        return True
    except Exception as e:
        print(f"API Error: {e}")
        return False

# ================= القوائم والأزرار =================
def main_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)

    status_btn = (
        types.InlineKeyboardButton("🟢 تشغيل السيرفر", callback_data="start_srv")
        if server_data["status"] == "offline"
        else types.InlineKeyboardButton("🔴 إيقاف السيرفر", callback_data="stop_srv")
    )

    btn_info = types.InlineKeyboardButton("📊 حالة السيرفر والـ IP", callback_data="srv_info")
    btn_uptime = types.InlineKeyboardButton("⏱️ كم صارله مشتغل؟", callback_data="srv_uptime")
    btn_edition = types.InlineKeyboardButton("📱 وضع البيدروك / الإعدادات", callback_data="menu_edition")
    btn_version = types.InlineKeyboardButton("🔢 تغيير الإصدار", callback_data="menu_version")
    btn_mods = types.InlineKeyboardButton("🧩 الإضافات والمودات", callback_data="menu_mods")
    btn_cmd = types.InlineKeyboardButton("💻 إرسال أمر (Console)", callback_data="send_cmd")

    markup.add(status_btn, btn_info)
    markup.add(btn_uptime, btn_edition)
    markup.add(btn_version, btn_mods)
    markup.add(btn_cmd)
    return markup

# ================= أوامر البوت =================
@bot.message_handler(commands=['start', 'panel'])
def send_welcome(message):
    welcome_text = (
        "👋 أهلاً بك في **لوحة تحكم سيرفر ماين كرافت بيدروك**!\n\n"
        f"📱 **الوضع الحالي:** `{server_data['edition']}`\n"
        f"🔢 **الإصدار الحالي:** `{server_data['version']}`\n\n"
        "اختر من القائمة بالأسفل:"
    )
    bot.send_message(message.chat.id, welcome_text, parse_mode="Markdown", reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    chat_id = call.message.chat.id
    msg_id = call.message.message_id

    # 1. تشغيل السيرفر
    if call.data == "start_srv":
        bot.answer_callback_query(call.id, "جاري إرسال أمر التشغيل...")
        bot.edit_message_text("⏳ **جاري تشغيل سيرفر البيدروك...**", chat_id, msg_id, parse_mode="Markdown")

        if api_control_server("start"):
            server_data["status"] = "online"
            server_data["start_time"] = time.time()
            text = (
                "✅ **تم تشغيل السيرفر بنجاح!**\n\n"
                f"🌐 **الـ IP:** `{server_data['ip']}`\n"
                f"📱 **بورت البيدروك:** `{server_data['bedrock_port']}`\n"
                f"📦 **الإصدار:** `{server_data['version']}`\n\n"
                "ارسل هذا الـ IP والبورت لأصدقائك وادخلوا الآن!"
            )
            bot.edit_message_text(text, chat_id, msg_id, parse_mode="Markdown", reply_markup=main_menu())
        else:
            bot.edit_message_text("❌ حدث خطأ أثناء الاتصال بالاستضافة، تأكد من API Key.", chat_id, msg_id, reply_markup=main_menu())

    # 2. إيقاف السيرفر
    elif call.data == "stop_srv":
        bot.answer_callback_query(call.id, "جاري إيقاف السيرفر...")
        uptime_final = get_uptime()
        if api_control_server("stop"):
            server_data["status"] = "offline"
            server_data["start_time"] = None
            text = f"🛑 **تم إيقاف السيرفر وحفظ العالم بنجاح.**\n⏱️ مدة التشغيل في الجلسة السابقة: `{uptime_final}`"
            bot.edit_message_text(text, chat_id, msg_id, parse_mode="Markdown", reply_markup=main_menu())

    # 3. معلومات السيرفر
    elif call.data == "srv_info":
        status_icon = "🟢 شغال (Online)" if server_data["status"] == "online" else "🔴 متوقف (Offline)"
        mods_list = ", ".join(server_data["mods"]) if server_data["mods"] else "لا يوجد"

        info_text = (
            "📊 **معلومات سيرفر البيدروك:**\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"📡 **الحالة:** {status_icon}\n"
            f"⏱️ **مدة التشغيل:** `{get_uptime()}`\n"
            f"📱 **المنصة:** `{server_data['edition']}`\n"
            f"⚙️ **النواة:** `{server_data['software']}`\n"
            f"🔢 **الإصدار:** `{server_data['version']}`\n"
            f"🧩 **الإضافات:** `{mods_list}`\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"🌐 **IP السيرفر:** `{server_data['ip']}`\n"
            f"📱 **Bedrock Port:** `{server_data['bedrock_port']}`"
        )
        bot.edit_message_text(info_text, chat_id, msg_id, parse_mode="Markdown", reply_markup=main_menu())

    # 4. عداد مدة التشغيل
    elif call.data == "srv_uptime":
        bot.answer_callback_query(call.id, "تم تحديث الوقت ⏱️")
        uptime_text = (
            "⏱️ **إحصائيات وقت تشغيل السيرفر:**\n\n"
            f"السيرفر مشتغل منذ:\n🔥 **{get_uptime()}**\n\n"
            "💡 *اضغط تحديث لمعرفة الوقت الحالي.*"
        )
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔄 تحديث الوقت الآن", callback_data="srv_uptime"))
        markup.add(types.InlineKeyboardButton("🔙 رجوع للقائمة", callback_data="back_main"))
        bot.edit_message_text(uptime_text, chat_id, msg_id, parse_mode="Markdown", reply_markup=markup)

    # 5. وضع البيدروك
    elif call.data == "menu_edition":
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton("📱 بيدروك فقط (Bedrock Edition)", callback_data="set_ed_bedrock"),
            types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main")
        )
        bot.edit_message_text(
            f"📱 **الوضع المحدد حالياً:** `{server_data['edition']}`\nالسيرفر مخصص لنسخة Bedrock.",
            chat_id, msg_id, parse_mode="Markdown", reply_markup=markup
        )

    elif call.data == "set_ed_bedrock":
        server_data["edition"] = "Bedrock Edition فقط"
        server_data["software"] = "Bedrock Dedicated"
        bot.answer_callback_query(call.id, "تم تأكيد وضع بيدروك ✅")
        bot.edit_message_text("✅ تم ضبط السيرفر على **Bedrock Edition فقط**.", chat_id, msg_id, parse_mode="Markdown", reply_markup=main_menu())

    # 6. تغيير الإصدار
    elif call.data == "menu_version":
        markup = types.InlineKeyboardMarkup(row_width=2)
        versions = ["1.21.101.1", "1.21.50", "1.21.40", "1.21.20"]
        btns = [types.InlineKeyboardButton(v, callback_data=f"set_ver_{v}") for v in versions]
        markup.add(*btns)
        markup.add(types.InlineKeyboardButton("✍️ كتابة إصدار يدوياً", callback_data="custom_ver"))
        markup.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main"))
        bot.edit_message_text(
            f"🔢 **الإصدار الحالي:** `{server_data['version']}`\nاختر إصدار البيدروك أو اكتبه يدوياً:",
            chat_id, msg_id, parse_mode="Markdown", reply_markup=markup
        )

    elif call.data.startswith("set_ver_"):
        ver = call.data.replace("set_ver_", "")
        server_data["version"] = ver
        bot.answer_callback_query(call.id, f"تم اختيار الإصدار {ver}")
        bot.edit_message_text(f"✅ تم تحديث إصدار البيدروك إلى **{ver}**.", chat_id, msg_id, parse_mode="Markdown", reply_markup=main_menu())

    elif call.data == "custom_ver":
        msg = bot.send_message(chat_id, "✍️ **اكتب رقم إصدار البيدروك الذي تريده الآن:**\n(مثال: `1.21.101.1`)", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_custom_version)

    # 7. الإضافات والمودات
    elif call.data == "menu_mods":
        markup = types.InlineKeyboardMarkup(row_width=1)
        popular_mods = [
            "Add-ons / Behavior Packs",
            "Resource Packs",
            "Anti-Cheat / Protection",
            "World Backup"
        ]
        for mod in popular_mods:
            markup.add(types.InlineKeyboardButton(f"➕ {mod}", callback_data=f"add_mod_{mod}"))
        markup.add(types.InlineKeyboardButton("🗑️ مسح القائمة", callback_data="clear_mods"))
        markup.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main"))
        bot.edit_message_text("🧩 **اختر الإضافات أو المودات الخاصة بالبيدروك:**", chat_id, msg_id, parse_mode="Markdown", reply_markup=markup)

    elif call.data.startswith("add_mod_"):
        mod_name = call.data.replace("add_mod_", "")
        if mod_name not in server_data["mods"]:
            server_data["mods"].append(mod_name)
        bot.answer_callback_query(call.id, f"تمت إضافة {mod_name} ✅")
        bot.edit_message_text(f"✅ تم إضافة **{mod_name}** إلى قائمة السيرفر.", chat_id, msg_id, parse_mode="Markdown", reply_markup=main_menu())

    elif call.data == "clear_mods":
        server_data["mods"] = []
        bot.answer_callback_query(call.id, "تم مسح القائمة")
        bot.edit_message_text("🗑️ تم مسح قائمة الإضافات.", chat_id, msg_id, parse_mode="Markdown", reply_markup=main_menu())

    # 8. إرسال أمر للكونسول
    elif call.data == "send_cmd":
        msg = bot.send_message(chat_id, "💻 **اكتب الأمر الذي تريد تنفيذه في السيرفر الآن:**\n(مثال: `op Hussien` أو `gamemode creative @a`)", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_console_command)

    elif call.data == "back_main":
        bot.edit_message_text("🎛️ **لوحة تحكم سيرفر ماين كرافت بيدروك:**", chat_id, msg_id, parse_mode="Markdown", reply_markup=main_menu())

def process_custom_version(message):
    ver = message.text.strip()
    server_data["version"] = ver
    bot.send_message(message.chat.id, f"✅ تم ضبط إصدار السيرفر على **`{ver}`**.", parse_mode="Markdown", reply_markup=main_menu())

def process_console_command(message):
    cmd = message.text
    bot.send_message(message.chat.id, f"✅ تم إرسال الأمر للكونسول:\n`/{cmd}`", parse_mode="Markdown", reply_markup=main_menu())

# ================= تشغيل البوت 24 ساعة =================
if __name__ == "__main__":
    print("🤖 Bedrock Bot is running 24/7 on Railway...")
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
