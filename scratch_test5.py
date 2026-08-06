import sqlite3
conn = sqlite3.connect('data/v3_metadata.db')
c = conn.cursor()
c.execute('SELECT key, value FROM key_value_store WHERE key LIKE "processed_fs_%"')
for row in c.fetchall():
    print(row)
