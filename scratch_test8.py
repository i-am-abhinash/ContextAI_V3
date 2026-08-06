import sqlite3
import os
try:
    conn = sqlite3.connect('contextai.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM key_value')
    print("contextai.db row count:", c.fetchone()[0])
except Exception as e:
    print('ERROR:', e)
