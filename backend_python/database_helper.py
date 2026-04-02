import sqlite3
import os

# Ruta dinámica para encontrar la base de datos en la raíz desde la carpeta backend_python
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database.db')

def inicializar_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Creamos la tabla de registros
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            estado TEXT,
            metrica REAL
        )
    ''')
    conn.commit()
    conn.close()

def insertar_registro(estado, metrica):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO registros (estado, metrica) VALUES (?, ?)", (estado, metrica))
        conn.commit()
        conn.close()
        print(f"📥 Registro guardado en DB: {estado} ({round(metrica, 2)})")
    except Exception as e:
        print(f"❌ Error al escribir en DB: {e}")

# Inicializar al importar
if __name__ == "__main__":
    inicializar_db()
    print("✅ Base de datos verificada/creada.")