from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
from collections import defaultdict
import random
import os
import sqlite3

load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

conexion = sqlite3.connect("memoria.db")
cursor = conexion.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS memoria (
    usuario TEXT,
    mensaje TEXT,
    respuesta TEXT
)
""")
conexion.commit()

historial = defaultdict(list)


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


def detectar_herramienta(texto: str):
    texto = texto.lower()

    if "hora" in texto:
        ahora = datetime.now().strftime("%H:%M:%S")
        return f"🕒 La hora es {ahora}"

    if "dado" in texto or "dados" in texto:
        numero = random.randint(1, 6)
        return f"🎲 Te salió un {numero}"

    if "día es hoy" in texto or "dia es hoy" in texto or "fecha" in texto:
        hoy = datetime.now().strftime("%d/%m/%Y")
        return f"📅 Hoy es {hoy}"

    if "mi id" in texto or "id de telegram" in texto:
        return "ID"

    return None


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

    historial[usuario].append({
        "role": "user",
        "content": texto
    })

    respuesta = client.responses.create(
        model="gpt-5.5",
        instructions="""
Eres Hugo Sánchez, el asistente personal de Juan.

Responde siempre en español.
No uses Markdown.
No uses **, __, #, listas Markdown ni bloques de código.
Escribe como si estuvieras enviando mensajes normales por Telegram.
Sé claro, amable y natural.
""",
        input=historial[usuario]
    )

    await update.message.reply_text(respuesta.output_text)

    historial[usuario].append({
        "role": "assistant",
        "content": respuesta.output_text
    })

    historial[usuario] = historial[usuario][-20:]

    cursor.execute(
        "INSERT INTO memoria (usuario, mensaje, respuesta) VALUES (?, ?, ?)",
        (str(usuario), texto, respuesta.output_text)
    )
    conexion.commit()


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("hora", hora))
app.add_handler(CommandHandler("dado", dado))
app.add_handler(CommandHandler("ayuda", ayuda))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder_mensaje))

print("🤖 Hugo Sánchez v2.0 con IA, memoria y herramientas iniciado...")

app.run_polling()