import kuzu
import sqlite3

try:
    # 1. Clean up SQLite
    conn = sqlite3.connect('data/v3_metadata.db')
    c = conn.cursor()
    c.execute("DELETE FROM contexts WHERE id LIKE 'ctx_auto_%'")
    conn.commit()
    conn.close()
    print("Deleted auto contexts from SQLite")
except Exception as e:
    print("SQLite cleanup error:", e)
