import sqlite3

try:
    conn = sqlite3.connect('data/v3_metadata.db')
    c = conn.cursor()
    c.execute("DELETE FROM contexts")
    conn.commit()
    conn.close()
    print("Deleted all contexts from SQLite")
except Exception as e:
    print("SQLite cleanup error:", e)
