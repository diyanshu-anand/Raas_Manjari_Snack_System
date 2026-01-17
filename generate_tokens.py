import sqlite3
con = sqlite3.connect("snacks.db")
cur = con.cursor()


tokens = [(f"TKN:{i:03}",0) for i in range (1,201)]

cur.executemany("INSERT INTO tokens VALUES (?,?)", tokens)

con.commit()
