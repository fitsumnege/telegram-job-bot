import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

# Conversation states
PHOTO, NAME, AGE, PHONE, SEX, EXPERIENCE, SKILLS, TITLE = range(8)

# Replace with your bot token
TOKEN = "8223270907:AAEy2WoKilg1zG07m53NowdDXT4I9e3eDCk"

# Replace with Telegram IDs of all admins
ADMIN_IDS = [123456789, 987654321]  # Add as many as needed

# Store applicants’ data
applicants = {}

# Start command (resets conversation)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["conversation_active"] = False
    applicants[update.message.from_user.id] = {}
    context.user_data["conversation_active"] = True

    await update.message.reply_text(
        "Welcome! Please upload your photo to apply.\n\n"
        "እንኳን በደህና መጡ! እባክዎ ፎቶዎን ያስገቡ።"
    )
    return PHOTO

# Handle photo upload with error check
async def photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    if update.message.photo:
        photo_file = await update.message.photo[-1].get_file()
        applicants[user_id]['photo'] = photo_file.file_id
    elif update.message.document and update.message.document.mime_type.startswith("image/"):
        photo_file = await update.message.document.get_file()
        applicants[user_id]['photo'] = photo_file.file_id
    else:
        await update.message.reply_text(
            "❌ Please upload a valid photo only!\n\n"
            "❌ እባክዎ ትክክለኛ ፎቶ ብቻ ያስገቡ።"
        )
        return PHOTO

    await update.message.reply_text(
        "✅ Great! Now enter your full name.\n\n"
        "✅ ጥሩ! አሁን እባክዎ ሙሉ ስምዎን ያስገቡ።"
    )
    return NAME

async def name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    applicants[user_id]['name'] = update.message.text
    await update.message.reply_text(
        "Enter your age.\n\nእባክዎ ዕድሜዎን ያስገቡ።"
    )
    return AGE

# Age validation
async def age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    age_text = update.message.text

    if not age_text.isdigit() or not (16 <= int(age_text) <= 100):
        await update.message.reply_text(
            "❌ Please enter a valid age (16-100).\n\n"
            "❌ እባክዎ ትክክለኛ ዕድሜ ያስገቡ (16-100)."
        )
        return AGE

    applicants[user_id]['age'] = age_text
    await update.message.reply_text(
        "Enter your phone number.\n\nእባክዎ ስልክ ቁጥርዎን ያስገቡ።"
    )
    return PHONE

async def phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    phone = update.message.text

    if not phone.isdigit():
        await update.message.reply_text(
            "❌ Please enter a valid phone number (digits only).\n\n"
            "❌ እባክዎ ትክክለኛ ስልክ ቁጥር ያስገቡ (ቁጥሮች ብቻ)."
        )
        return PHONE

    applicants[user_id]['phone'] = phone
    await update.message.reply_text(
        "Enter your sex (Male/Female).\n\nእባክዎ ፆታዎን ያስገቡ (ወንድ/ሴት)።"
    )
    return SEX

# Sex validation
async def sex(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    sex_text = update.message.text.lower()

    if sex_text not in ['male', 'female', 'ወንድ', 'ሴት']:
        await update.message.reply_text(
            "❌ Please enter a valid sex: Male or Female.\n\n"
            "❌ እባክዎ ፆታዎን ያስገቡ (ወንድ/ሴት)."
        )
        return SEX

    applicants[user_id]['sex'] = update.message.text
    await update.message.reply_text(
        "How many years of experience do you have?\n\nእባክዎ የሥራ ልምድ በአመት ያስገቡ።"
    )
    return EXPERIENCE

async def experience(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    applicants[user_id]['experience'] = update.message.text
    await update.message.reply_text(
        "List your skills.\n\nእባክዎ ችሎታዎትን ይጻፉ።"
    )
    return SKILLS

async def skills(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    applicants[user_id]['skills'] = update.message.text
    await update.message.reply_text(
        "Enter the job title you are applying for.\n\nእባክዎ የሚጠይቁትን የስራ መደብ ያስገቡ።"
    )
    return TITLE

async def title(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    applicants[user_id]['title'] = update.message.text
    data = applicants[user_id]

    # Confirmation to applicant
    await update.message.reply_text(
        f"✅ Application Submitted!\n\n"
        f"👤 Name / ስም: {data['name']}\n"
        f"🎂 Age / እድሜ: {data['age']}\n"
        f"📞 Phone / ስልክ: {data['phone']}\n"
        f"⚧ Sex / ፆታ: {data['sex']}\n"
        f"💼 Experience / ልምድ: {data['experience']} years\n"
        f"🛠 Skills / ክህሎቶች: {data['skills']}\n"
        f"📌 Desired Title / የሚፈልጉት ስራ: {data['title']}\n\n"
        "Your photo is below / ፎቶዎ በታች ነው"
    )

    await context.bot.send_photo(
        chat_id=user_id,
        photo=data['photo'],
        caption="Applicant Photo / የመግቢያ ፎቶ"
    )

    # Final follow-up message
    await update.message.reply_text(
        "📩 Thank you for your application! We will contact you shortly.\n\n"
        "📩 ስለ መረጃዎ እናመሰግናለን! በቅርቡ እናገናኝዎታለን።"
    )

    # Send to all admins
    for admin in ADMIN_IDS:
        await context.bot.send_message(
            chat_id=admin,
            text=(
                "📥 New Job Application Received\n\n"
                f"👤 Name: {data['name']}\n"
                f"🎂 Age: {data['age']}\n"
                f"📞 Phone: {data['phone']}\n"
                f"⚧ Sex: {data['sex']}\n"
                f"💼 Experience: {data['experience']} years\n"
                f"🛠 Skills: {data['skills']}\n"
                f"📌 Desired Title: {data['title']}"
            )
        )
        await context.bot.send_photo(
            chat_id=admin,
            photo=data['photo'],
            caption=f"Applicant Photo of {data['name']}"
        )

    context.user_data["conversation_active"] = False
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Application cancelled.\n\nማመልከቻዎ ተሰርዟል።"
    )
    context.user_data["conversation_active"] = False
    return ConversationHandler.END

def main():
    app = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            PHOTO: [MessageHandler(filters.PHOTO | filters.Document.IMAGE, photo)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, name)],
            AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, age)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, phone)],
            SEX: [MessageHandler(filters.TEXT & ~filters.COMMAND, sex)],
            EXPERIENCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, experience)],
            SKILLS: [MessageHandler(filters.TEXT & ~filters.COMMAND, skills)],
            TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, title)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
