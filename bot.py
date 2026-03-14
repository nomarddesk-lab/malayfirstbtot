import os
import threading
from datetime import datetime
from flask import Flask
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# --- Pelayan Web untuk Render.com (Health Check) ---
app = Flask(__name__)

@app.route('/')
def health_check():
    return "Chef Gari Bot sedang aktif! Jom masak!", 200

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

# --- Kandungan Bot (Resipi & Ilmu Masakan Malaysia) ---

LEARNING_CONTENT = [
    # Hari 1: Nasi Lemak
    "🍳 *Hari 1: Nasi Lemak (Kebanggaan Malaysia)*\n\n"
    "Nasi Lemak adalah hidangan kebangsaan kita! Rahsianya terletak pada nasi yang berlemak dan sambal yang seimbang.\n\n"
    "*Bahan Utama:*\n"
    "- Beras, Santan, Daun Pandan, Halia.\n"
    "- Ikan Bilis, Kacang Tanah, Telur Rebus, Timun.\n\n"
    "*Cara Ringkas:*\n"
    "1. Tanak nasi bersama santan, sedikit garam, halia dan daun pandan.\n"
    "2. Tumis cili giling dengan bawang merah, bawang putih, dan air asam jawa sehingga pecah minyak untuk sambal.\n"
    "3. Hidangkan bersama ulaman dan lauk kegemaran!",

    # Hari 2: Satay Ayam
    "🍢 *Hari 2: Satay Ayam & Kuah Kacang*\n\n"
    "Satay dikenali dengan aroma bakaran arang dan perapan rempah ratus.\n\n"
    "*Rahsia Perapan:*\n"
    "- Kunyit (untuk warna kuning keemasan).\n"
    "- Serai, Lengkuas, dan Jintan.\n\n"
    "*Tips Chef:*\n"
    "Gunakan batang serai untuk menyapu minyak pada satay semasa membakar supaya daging kekal lembap dan wangi!",

    # Hari 3: Laksa Malaysia
    "🍜 *Hari 3: Kepelbagaian Laksa*\n\n"
    "Malaysia mempunyai pelbagai jenis laksa mengikut negeri!\n"
    "- *Laksa Utara:* Kuah ikan yang masam (asam laksa).\n"
    "- *Laksa Sarawak:* Kuah lemak rempah dengan udang.\n"
    "- *Laksam:* Mi gulung dengan kuah putih berlemak.\n\n"
    "Manakah kegemaran anda? Kesemuanya menggunakan herba segar seperti daun kesum dan bunga kantan."
]

QUIZ_DATA = [
    {
        "question": "Apakah bahan utama yang memberikan aroma wangi pada Nasi Lemak?",
        "options": ["Daun Pandan", "Kayu Manis", "Lada Hitam"],
        "correct": 0
    },
    {
        "question": "Rempah manakah yang memberikan warna kuning pada perapan Satay?",
        "options": ["Cili", "Kunyit", "Jintan Manis"],
        "correct": 1
    },
    {
        "question": "Daun apakah yang sering digunakan dalam kuah Laksa untuk aroma yang unik?",
        "options": ["Daun Kari", "Daun Sup", "Daun Kesum"],
        "correct": 2
    }
]

# --- Logik Bot ---
user_progress = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_progress:
        user_progress[user_id] = {"day": 0, "quiz_day": 0, "last_learned_date": None}
    
    # Menu dalam Bahasa Melayu
    keyboard = [
        ["Mula Belajar Memasak 🍳", "Kuiz Masakan 🧠"],
        ["Rehat Sekejap ☕"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    welcome_text = (
        f"Selamat Datang ke *Chef Gari Bot*! 👨‍🍳🇲🇾\n\n"
        "Saya akan mengajar anda rahsia masakan terbaik Malaysia langkah demi langkah.\n"
        "Sila pilih menu di bawah untuk bermula."
    )
    await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    
    if user_id not in user_progress:
        user_progress[user_id] = {"day": 0, "quiz_day": 0, "last_learned_date": None}

    if text == "Mula Belajar Memasak 🍳":
        current_day = user_progress[user_id]["day"]
        today = str(datetime.now().date())
        
        if user_progress[user_id]["last_learned_date"] == today:
            await update.message.reply_text("Anda sudah belajar resipi hari ini! Jumpa lagi esok untuk menu baru. ✨")
            return

        if current_day < len(LEARNING_CONTENT):
            await update.message.reply_text(LEARNING_CONTENT[current_day], parse_mode='Markdown')
            user_progress[user_id]["day"] += 1
            user_progress[user_id]["last_learned_date"] = today
        else:
            await update.message.reply_text("Tahniah! Anda telah mempelajari semua resipi asas. Tunggu kemas kini seterusnya!")

    elif text == "Kuiz Masakan 🧠":
        current_quiz_idx = user_progress[user_id]["quiz_day"]
        
        if current_quiz_idx < len(QUIZ_DATA):
            q = QUIZ_DATA[current_quiz_idx]
            buttons = [[InlineKeyboardButton(opt, callback_data=f"quiz_{idx}")] for idx, opt in enumerate(q["options"])]
            reply_markup = InlineKeyboardMarkup(buttons)
            await update.message.reply_text(f"Soalan Kuiz:\n\n{q['question']}", reply_markup=reply_markup)
        else:
            await update.message.reply_text("Anda telah menjawab semua kuiz! Anda memang pakar masakan! 🌟")

    elif text == "Rehat Sekejap ☕":
        await update.message.reply_text("Baiklah, pergi minum kopi dulu! Saya tunggu anda di sini untuk sesi memasak seterusnya. 👨‍🍳")

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()
    
    current_quiz_idx = user_progress[user_id]["quiz_day"]
    if current_quiz_idx >= len(QUIZ_DATA):
        return

    selected_option = int(query.data.split("_")[1])
    if selected_option == QUIZ_DATA[current_quiz_idx]["correct"]:
        feedback = "Betul tepat sekali! ✅\n\n"
    else:
        feedback = "Aduh, salah tu! Cubaan yang baik.\n\n"
    
    feedback += "Teruskan belajar untuk jadi Chef yang hebat! Jumpa lagi esok! 🌟"
    user_progress[user_id]["quiz_day"] += 1
    await query.edit_message_text(text=feedback)

if __name__ == '__main__':
    # Jalankan Flask di thread berasingan
    threading.Thread(target=run_flask, daemon=True).start()
    
    TOKEN = os.environ.get("TELEGRAM_TOKEN")
    if not TOKEN:
        print("RALAT KRITIKAL: Pembolehubah persekitaran TELEGRAM_TOKEN tidak dijumpai.")
        exit(1)
    
    print("Memulakan Chef Gari Bot (Versi Malaysia)...")
    application = ApplicationBuilder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    application.add_handler(CallbackQueryHandler(handle_callback))
    
    application.run_polling()
