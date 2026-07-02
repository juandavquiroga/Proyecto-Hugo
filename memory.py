from collections import defaultdict
import sqlite3

historial = defaultdict(list)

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


def agregar_usuario(usuario, texto):
    historial[usuario].append({
        "role": "user",
        "content": texto
    })


def agregar_respuesta(usuario, respuesta):
    historial[usuario].append({
        "role": "assistant",
        "content": respuesta
    })

    historial[usuario] = historial[usuario][-20:]


def guardar_en_db(usuario, texto, respuesta):
    cursor.execute(
        "INSERT INTO memoria (usuario, mensaje, respuesta) VALUES (?, ?, ?)",
        (str(usuario), texto, respuesta)
    )
    conexion.commit()