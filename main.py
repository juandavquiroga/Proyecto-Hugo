from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from datetime import datetime
import random

from config import TELEGRAM_TOKEN, client
from prompts import HUGO_PROMPT
from tools import detectar_herramienta
from memory import historial, agregar_usuario, agregar_respuesta, guardar_en_db


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("¡Hola! Soy Hugo Sánchez, tu asistente personal 🤖")


async def hora(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ahora = datetime.now().strftime("%H:%M:%S")
    await update.message.reply_text(f"🕒 La hora es {ahora}")


async def dado(update: Update, context: ContextTypes.DEFAULT_TYPE):
    numero = random.randint(1, 6)
    await update.message.reply_text(f"🎲 Te salió un {numero}")


async def ayuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Comandos disponibles:\n"
        "/start - Iniciar Hugo\n"
        "/hora - Ver la hora\n"
        "/dado - Lanzar un dado\n"
        "/ayuda - Ver comandos\n\n"
        "También puedes escribir:\n"
        "- ¿Qué hora es?\n"
        "- Lanza un dado\n"
        "- ¿Qué día es hoy?\n"
        "- ¿Cuál es mi ID?\n\n"
        "Y también puedes hacerme preguntas normales con IA."
    )


async def responder_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text
    usuario = update.effective_user.id

    resultado_herramienta = detectar_herramienta(texto)

    if resultado_herramienta == "ID":
        await update.message.reply_text(f"🆔 Tu ID de Telegram es: {usuario}")
        return

    if resultado_herramienta:
        await update.message.reply_text(resultado_herramienta)
        return

    agregar_usuario(usuario, texto)

    respuesta = client.responses.create(
        model="gpt-5.5",
        instructions=HUGO_PROMPT,
        input=historial[usuario]
    )

    await update.message.reply_text(respuesta.output_text)

    agregar_respuesta(usuario, respuesta.output_text)
    guardar_en_db(usuario, texto, respuesta.output_text)


app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("hora", hora))
app.add_handler(CommandHandler("dado", dado))
app.add_handler(CommandHandler("ayuda", ayuda))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder_mensaje))

print("🤖 Hugo Sánchez v3.0 modular iniciado...")

app.run_polling()