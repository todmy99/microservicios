import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "inventario.db")  #base de datos dentro de inventario

def crear_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventario (
            producto_id INTEGER PRIMARY KEY,
            cantidad INTEGER NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

#funcion para actualizar stock
def actualizar_stock(producto_id, cantidad):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO inventario (producto_id, cantidad) VALUES (?, ?)", (producto_id, cantidad))
    conn.commit()
    conn.close()

#funcion para obtener stock
def obtener_stock(producto_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT cantidad FROM inventario WHERE producto_id = ?", (producto_id,))
    stock = cursor.fetchone()
    conn.close()
    return stock[0] if stock else 0