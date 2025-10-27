import telebot
import subprocess
import os
import tempfile

# 🔑 Вставь сюда свой Telegram токен
TELEGRAM_TOKEN = "8284700705:AAFT_Dmcw4Ed4d_vB_iBmuzZRPYicNh8Jgs"

bot = telebot.TeleBot(TELEGRAM_TOKEN)

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "👋 Привет! Я Sherlock Bot.\n"
        "Отправь команду:\n\n"
        "`/search username`\n\n"
        "и я найду все профили с таким ником 🔍",
        parse_mode="Markdown"
    )

@bot.message_handler(commands=["search"])
def search_user(message):
    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "⚠️ Укажи имя пользователя: `/search username`", parse_mode="Markdown")
            return

        username = parts[1]
        bot.reply_to(message, f"🔎 Ищу профили для: *{username}*...\n(Это может занять 30–60 секунд)", parse_mode="Markdown")

        sherlock_path = os.path.join(os.getcwd(), "sherlock")
        result_file = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")
        result_path = result_file.name
        result_file.close()

        # 🔍 Запускаем Sherlock как подпроцесс
        cmd = ["python", "-m", "sherlock_project", username, "--print-found", "--timeout", "5"]
        process = subprocess.Popen(cmd, cwd=sherlock_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        output, error = process.communicate()

        if output.strip():
            with open(result_path, "w", encoding="utf-8") as f:
                f.write(output)
            bot.send_document(message.chat.id, open(result_path, "rb"), caption=f"✅ Результаты для `{username}`", parse_mode="Markdown")
            os.remove(result_path)
        else:
            bot.reply_to(message, f"❌ Не найдено профилей для `{username}`.", parse_mode="Markdown")

    except Exception as e:
        bot.reply_to(message, f"⚠️ Ошибка: `{str(e)}`", parse_mode="Markdown")

print("🤖 Sherlock Bot запущен...")
bot.polling(none_stop=True)
