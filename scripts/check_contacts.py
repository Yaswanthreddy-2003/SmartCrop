import sqlite3
p = r'C:/Users/Hey/Desktop/capstone-project/db.sqlite3'
conn = sqlite3.connect(p)
c = conn.cursor()
try:
    c.execute('SELECT count(*) FROM advisory_contact')
    print(c.fetchone()[0])
except Exception as e:
    print('ERR', e)
conn.close()
