import sqlite3
conn = sqlite3.connect('data/v3_metadata.db')
c = conn.cursor()
c.execute('SELECT path FROM folders')
for row in c.fetchall():
    print(row)
