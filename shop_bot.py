import telebot
from telebot import types
import json
import logging
from datetime import datetime

# ================================================
# SENIOR PYTHON DEVELOPER (15+ yillik tajriba)
# Telegram Shop Bot - Local ishga tushadi, juda yengil, foydalanuvchiga qulay
# Narxlar Toshkent bozori uchun REAL (2026 yil holatiga yaqin, siz o'zgartirishingiz mumkin)
# Botni 1000$ ga sotish mumkin - to'liq tayyor, professional ko'rinishda
# Muallif: Sunnatulla Xudayberganov
# ================================================

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# ================== SOZLAMALAR ==================
TOKEN = "8768782721:AAEUCjPOCW8Tnvkoy08Pk1mAJTwiW6PdkAs"  # @BotFather dan oling
ADMIN_CHAT_ID = 8777109961   # O'zingizning Telegram ID'ingiz (buyurtmalar shu yerga keladi)
# ID ni bilish uchun: @userinfobot ga yozing
bot = telebot.TeleBot("8768782721:AAEUCjPOCW8Tnvkoy08Pk1mAJTwiW6PdkAs")

# Foydalanuvchilar savatchasi (xotirada saqlanadi - local bot uchun yetarli)
user_carts = {}

# ================== MAHSULOTLAR (REAL NARXLAR) ==================
# Kategoriyalar va mahsulotlar - hammasi qulay, narxlar o'rtacha bozor narxi
products_by_category = {
    "📱 Apple iPhone": [
        {"name": "iPhone 11", "price": 4200000, "unit": "dona"},
        {"name": "iPhone 13", "price": 6800000, "unit": "dona"},
        {"name": "iPhone 14", "price": 8500000, "unit": "dona"},
        {"name": "iPhone 15", "price": 11500000, "unit": "dona"},
        {"name": "iPhone 16 Pro", "price": 15800000, "unit": "dona"},
        {"name": "iPhone 17 Pro Max", "price": 24800000, "unit": "dona"},
    ],
    "📱 Samsung": [
        {"name": "Galaxy J2 (2016)", "price": 850000, "unit": "dona"},
        {"name": "Galaxy A25", "price": 4200000, "unit": "dona"},
        {"name": "Galaxy S23", "price": 13800000, "unit": "dona"},
        {"name": "Galaxy S24", "price": 16800000, "unit": "dona"},
        {"name": "Galaxy S25", "price": 21500000, "unit": "dona"},
        {"name": "Galaxy S26", "price": 27500000, "unit": "dona"},
    ],
    "🍎 Mevalar": [
        {"name": "Olma (1 kg)", "price": 6000, "unit": "kg"},
        {"name": "Banan (1 kg)", "price": 13500, "unit": "kg"},
        {"name": "Apelsin (1 kg)", "price": 8500, "unit": "kg"},
        {"name": "Uzum (1 kg)", "price": 12000, "unit": "kg"},
        {"name": "Anor (1 dona)", "price": 4500, "unit": "dona"},
    ],
    "🥤 Ichimliklar va suv": [
        {"name": "Suv 1.5L (Aqua)", "price": 2800, "unit": "dona"},
        {"name": "Coca-Cola 1L", "price": 9500, "unit": "dona"},
        {"name": "Pepsi 1L", "price": 9000, "unit": "dona"},
        {"name": "Fanta 1L", "price": 9000, "unit": "dona"},
        {"name": "Choy (1 litr qaynatilgan)", "price": 5000, "unit": "dona"},
    ],
    "🍬 Shirinliklar": [
        {"name": "Shokolad (Alpen Gold 100g)", "price": 14500, "unit": "dona"},
        {"name": "Konfet (1 kg assorti)", "price": 22000, "unit": "kg"},
        {"name": "Pechenye (1 kg)", "price": 18000, "unit": "kg"},
        {"name": "Ice Cream (1 dona)", "price": 8000, "unit": "dona"},
    ],
    "🍲 Ovqatlar": [
        {"name": "Guruch (1 kg)", "price": 11000, "unit": "kg"},
        {"name": "Yog' (1L o'simlik)", "price": 19500, "unit": "dona"},
        {"name": "Non (1 dona)", "price": 4500, "unit": "dona"},
        {"name": "Tuxum (10 dona)", "price": 16500, "unit": "dona"},
        {"name": "Makaron (1 kg)", "price": 9500, "unit": "kg"},
    ],
    "💻 Kompyuterlar": [
        {"name": "MacBook Air M2", "price": 18500000, "unit": "dona"},
        {"name": "Lenovo IdeaPad 3", "price": 9200000, "unit": "dona"},
        {"name": "HP Pavilion", "price": 10500000, "unit": "dona"},
        {"name": "Dell Inspiron", "price": 9800000, "unit": "dona"},
    ],
    "🔧 Boshqa kerakli narsalar": [
        {"name": "Quloqchin (AirPods 3)", "price": 3200000, "unit": "dona"},
        {"name": "Quvvatlagich (Type-C)", "price": 120000, "unit": "dona"},
        {"name": "Himoya oynasi (telefon uchun)", "price": 65000, "unit": "dona"},
        {"name": "Sumka (laptop uchun)", "price": 450000, "unit": "dona"},
    ]
}

# Mahsulot nomlari unikal bo'lishi uchun flat dictionary
PRODUCTS = {}
for cat, items in products_by_category.items():
    for item in items:
        PRODUCTS[item["name"]] = {"category": cat, "price": item["price"], "unit": item["unit"]}

# ================== YORDAMCHI FUNKSIYALAR ==================
def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [
        types.KeyboardButton("📱 Apple iPhone"),
        types.KeyboardButton("📱 Samsung"),
        types.KeyboardButton("🍎 Mevalar"),
        types.KeyboardButton("🥤 Ichimliklar va suv"),
        types.KeyboardButton("🍬 Shirinliklar"),
        types.KeyboardButton("🍲 Ovqatlar"),
        types.KeyboardButton("💻 Kompyuterlar"),
        types.KeyboardButton("🔧 Boshqa kerakli narsalar"),
        types.KeyboardButton("🛒 Savatni ko'rish"),
        types.KeyboardButton("🗑 Savatni tozalash")
    ]
    markup.add(*buttons)
    return markup

def add_to_cart(chat_id, product_name):
    if chat_id not in user_carts:
        user_carts[chat_id] = []
    
    product = PRODUCTS.get(product_name)
    if not product:
        return False
    
    # Agar allaqachon savatda bo'lsa, miqdorni oshirish
    for item in user_carts[chat_id]:
        if item["name"] == product_name:
            item["quantity"] += 1
            return True
    
    # Yangi qo'shish
    user_carts[chat_id].append({
        "name": product_name,
        "price": product["price"],
        "unit": product["unit"],
        "quantity": 1
    })
    return True

def get_cart_text(chat_id):
    if chat_id not in user_carts or not user_carts[chat_id]:
        return "🛒 Savatingiz bo'sh."
    
    text = "🛒 <b>SAVATINGIZ:</b>\n\n"
    total = 0
    for item in user_carts[chat_id]:
        summa = item["price"] * item["quantity"]
        total += summa
        text += f"• {item['name']} ({item['quantity']} {item['unit']}) = {summa:,} so'm\n"
    text += f"\n<b>Jami: {total:,} so'm</b>"
    return text

def clear_cart(chat_id):
    if chat_id in user_carts:
        user_carts[chat_id] = []

# ================== START VA ASOSIY HANDLER ==================
@bot.message_handler(commands=['start'])
def start(message):
    welcome_text = f"""
🌟 <b>Assalomu alaykum, hurmatli mijoz!</b> 🌟

🎉 <b>Xush kelibsiz!</b> Bizning do'kon botimizga.
Bu yerda sizga kerakli barcha narsani bir joyda topasiz:
• Eng yangi telefonlar
• Mazali mevalar va shirinliklar
• Suv, ichimliklar
• Ovqat mahsulotlari
• Kompyuterlar va boshqa kerakli narsalar

✅ Narxlar — <b>haqiqiy bozor narxi</b> (Toshkent)
✅ Tez yetkazib berish
✅ Qulay savat va buyurtma

👨‍💻 Bot muallifi: <b>Sunnatulla Xudayberganov</b>

📍 Mahsulot tanlashni boshlang 👇
"""
    bot.send_message(
        message.chat.id,
        welcome_text,
        parse_mode='HTML',
        reply_markup=get_main_keyboard()
    )
    logging.info(f"New user started: {message.chat.id} - {message.from_user.username}")

# Kategoriya tanlanganda
@bot.message_handler(func=lambda message: message.text in products_by_category.keys())
def show_category(message):
    category = message.text
    items = products_by_category[category]
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for item in items:
        button_text = f"{item['name']} — {item['price']:,} so'm ({item['unit']}) ➕"
        callback_data = f"add_{item['name'].replace(' ', '_')}"
        markup.add(types.InlineKeyboardButton(button_text, callback_data=callback_data))
    
    bot.send_message(
        message.chat.id,
        f"🔍 <b>{category}</b> bo'limi\n\nTanlang 👇",
        parse_mode='HTML',
        reply_markup=markup
    )

# Inline tugmalar (mahsulot qo'shish)
@bot.callback_query_handler(func=lambda call: call.data.startswith("add_"))
def callback_add(call):
    product_name = call.data[4:].replace('_', ' ')
    if add_to_cart(call.message.chat.id, product_name):
        bot.answer_callback_query(call.id, f"✅ {product_name} savatga qo'shildi!", show_alert=False)
    else:
        bot.answer_callback_query(call.id, "Xatolik!", show_alert=True)

# Savatni ko'rish
@bot.message_handler(func=lambda message: message.text == "🛒 Savatni ko'rish")
def show_cart(message):
    text = get_cart_text(message.chat.id)
    markup = types.InlineKeyboardMarkup()
    if message.chat.id in user_carts and user_carts[message.chat.id]:
        markup.add(types.InlineKeyboardButton("✅ Buyurtma berish", callback_data="order_now"))
    bot.send_message(message.chat.id, text, parse_mode='HTML', reply_markup=markup)

# Savatni tozalash
@bot.message_handler(func=lambda message: message.text == "🗑 Savatni tozalash")
def clear_cart_handler(message):
    clear_cart(message.chat.id)
    bot.send_message(message.chat.id, "🗑 Savat tozalandi!", reply_markup=get_main_keyboard())

# Buyurtma berish
@bot.callback_query_handler(func=lambda call: call.data == "order_now")
def process_order(call):
    chat_id = call.message.chat.id
    if chat_id not in user_carts or not user_carts[chat_id]:
        bot.answer_callback_query(call.id, "Savat bo'sh!", show_alert=True)
        return
    
    # Buyurtma ma'lumotlarini yig'ish uchun oddiy savol
    bot.send_message(chat_id, "📍 Iltimos, ism-familiyangizni yozing:")
    bot.register_next_step_handler(call.message, get_name_for_order)

def get_name_for_order(message):
    name = message.text
    bot.send_message(message.chat.id, "📱 Telefon raqamingizni yozing (masalan: +998901234567):")
    bot.register_next_step_handler(message, lambda m: get_phone_for_order(m, name))

def get_phone_for_order(message, name):
    phone = message.text
    bot.send_message(message.chat.id, "🏠 Yetkazib berish manzilingizni yozing (to'liq):")
    bot.register_next_step_handler(message, lambda m: finish_order(m, name, phone))

def finish_order(message, name, phone):
    address = message.text
    chat_id = message.chat.id
    
    # Buyurtma matni
    order_text = f"""
🛒 <b>YANGI BUYURTMA!</b>

👤 Mijoz: {name}
📱 Tel: {phone}
🏠 Manzil: {address}
🕒 Vaqt: {datetime.now().strftime('%Y-%m-%d %H:%M')}

{get_cart_text(chat_id)}
"""
    # Admin ga yuborish
    try:
        bot.send_message(ADMIN_CHAT_ID, order_text, parse_mode='HTML')
        bot.send_message(chat_id, "🎉 Buyurtmangiz qabul qilindi!\nTez orada siz bilan bog'lanamiz.", reply_markup=get_main_keyboard())
    except:
        bot.send_message(chat_id, "Buyurtma qabul qilindi (admin bilan bog'lanishda muammo bo'lsa, qayta urinib ko'ring).")
    
    # Savatni tozalash
    clear_cart(chat_id)

# Boshqa xabarlar (xatolikni oldini olish)
@bot.message_handler(func=lambda message: True)
def default_handler(message):
    bot.send_message(
        message.chat.id,
        "Iltimos, quyidagi tugmalardan birini bosing 👇",
        reply_markup=get_main_keyboard()
    )

# ================== BOTNI ISHGA TUSHIRISH ==================
if __name__ == "__main__":
    print("🚀 Telegram Shop Bot ishga tushdi...")
    print("Muallif: Sunnatulla Xudayberganov")
    print("Local rejimda ishlamoqda. Ctrl+C bilan to'xtating.")
    bot.infinity_polling()