import os
import telebot
from telebot import types

# 1. BotFather dan olgan tokeningizni qo'shtirnoq ichiga yozing:
# Masalan: TOKEN = "123456789:AAH..."
TOKEN = os.getenv("BOT_TOKEN", "9061499234:AAGkWqB8nSMfgoHAzo8SAUPjDPf_nA2mrtM")

# 2. Zakazlar kelishi kerak bo'lgan o'zingizning Telegram ID raqamingizni yozing:
# Masalan: ADMIN_ID = 8076757206
ADMIN_ID_RAW = os.getenv("ADMIN_ID", "0")
ADMIN_ID = int(ADMIN_ID_RAW) if str(ADMIN_ID_RAW).isdigit() else 0

bot = telebot.TeleBot(TOKEN)

# Mahsulotlar va ularning narxlari (so'mda)
MENU = {
    "🌭 Hot-dog": 15000,
    "🍕 Pitsa": 65000,
    "🌯 Lavash": 28000,
}

# Foydalanuvchilarning tanlagan buyurtmalari
user_orders = {}


def send_main_menu(chat_id, first_name=""):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_menu = types.KeyboardButton("🍔 Menyu")
    btn_contact = types.KeyboardButton("📞 Aloqa")
    markup.add(btn_menu, btn_contact)

    greeting = f"Assalomu alaykum, {first_name}!\n" if first_name else ""
    bot.send_message(
        chat_id,
        f"{greeting}**@diyorkafee_bot** fast-food botiga xush kelibsiz!\n"
        "Mahsulotlarni ko'rish va buyurtma berish uchun **🍔 Menyu** tugmasini bosing.",
        parse_mode="Markdown",
        reply_markup=markup,
    )


@bot.message_handler(commands=["start"])
def handle_start(message):
    send_main_menu(message.chat.id, message.from_user.first_name)


@bot.message_handler(func=lambda message: message.text in ["🍔 Menyu", "📞 Aloqa", "🔙 Orqaga"])
def handle_navigation(message):
    if message.text == "🍔 Menyu":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        product_buttons = [types.KeyboardButton(item) for item in MENU.keys()]
        back_button = types.KeyboardButton("🔙 Orqaga")
        markup.add(*product_buttons)
        markup.add(back_button)

        menu_lines = ["📋 **Bizning menyu va narxlar:**\n"]
        for item, price in MENU.items():
            menu_lines.append(f"{item} — {price:,} so'm")
        menu_lines.append("\nBuyurtma berish uchun mahsulotni tanlang 👇")

        bot.send_message(
            message.chat.id,
            "\n".join(menu_lines),
            parse_mode="Markdown",
            reply_markup=markup,
        )

    elif message.text == "📞 Aloqa":
        bot.send_message(
            message.chat.id,
            "📞 **Biz bilan bog'lanish:**\n"
            "Bot: @diyorkafee_bot\n"
            "Savol va takliflar uchun administratorga murojaat qiling.",
            parse_mode="Markdown",
        )

    elif message.text == "🔙 Orqaga":
        send_main_menu(message.chat.id, message.from_user.first_name)


@bot.message_handler(func=lambda message: message.text in MENU.keys())
def handle_product_selection(message):
    product = message.text
    price = MENU[product]
    user_orders[message.chat.id] = {"product": product, "price": price}

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    phone_btn = types.KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True)
    back_btn = types.KeyboardButton("🔙 Orqaga")
    markup.add(phone_btn, back_btn)

    bot.send_message(
        message.chat.id,
        f"Siz **{product}** ({price:,} so'm) tanladingiz.\n\n"
        "Buyurtmani rasmiylashtirish uchun pastdagi tugma orqali telefon raqamingizni yuboring:",
        parse_mode="Markdown",
        reply_markup=markup,
    )


@bot.message_handler(content_types=["contact"])
def handle_contact(message):
    chat_id = message.chat.id
    if chat_id not in user_orders:
        bot.send_message(chat_id, "Avval menyudan mahsulot tanlang.")
        return

    order = user_orders[chat_id]
    phone = message.contact.phone_number
    customer_name = message.from_user.first_name or "Mijoz"
    username = f"@{message.from_user.username}" if message.from_user.username else "yo'q"

    bot.send_message(
        chat_id,
        f"✅ **Buyurtmangiz qabul qilindi!**\n\n"
        f"🍔 Mahsulot: {order['product']}\n"
        f"💰 Narxi: {order['price']:,} so'm\n"
        f"📞 Telefon: {phone}\n\n"
        "Tez orada siz bilan bog'lanamiz!",
        parse_mode="Markdown",
    )

    if ADMIN_ID != 0:
        try:
            bot.send_message(
                ADMIN_ID,
                f"🆕 **YANGI BUYURTMA (@diyorkafee_bot)**\n\n"
                f"👤 Ismi: {customer_name}\n"
                f"🔗 Username: {username}\n"
                f"📞 Telefon: {phone}\n"
                f"🍔 Mahsulot: {order['product']}\n"
                f"💰 Summa: {order['price']:,} so'm",
                parse_mode="Markdown",
            )
        except Exception as error:
            print(f"Adminga xabar yuborishda xatolik: {error}")
    else:
        print("Diqqat: ADMIN_ID kiritilmagan, buyurtma adminga yuborilmadi.")

    del user_orders[chat_id]
    send_main_menu(chat_id)


if __name__ == "__main__":
    print("@diyorkafee_bot ishga tushdi...")
    bot.polling(none_stop=True)
