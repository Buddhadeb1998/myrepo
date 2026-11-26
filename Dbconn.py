import sqlite3

def connection():
    con=sqlite3.connect("./Database.db",check_same_thread=False)
    cursor=con.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    return con,cursor
    