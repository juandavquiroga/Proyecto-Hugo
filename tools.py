from datetime import datetime
import random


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