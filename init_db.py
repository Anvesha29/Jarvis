"""Create jarvis.db with required tables if missing."""
import sqlite3

con = sqlite3.connect("jarvis.db")
cursor = con.cursor()

cursor.execute(
    """CREATE TABLE IF NOT EXISTS sys_command(
        id INTEGER PRIMARY KEY,
        name VARCHAR(100),
        path VARCHAR(1000))"""
)
cursor.execute(
    """CREATE TABLE IF NOT EXISTS web_command(
        id INTEGER PRIMARY KEY,
        name VARCHAR(100),
        url VARCHAR(1000))"""
)
cursor.execute(
    """CREATE TABLE IF NOT EXISTS contacts(
        id INTEGER PRIMARY KEY,
        name VARCHAR(200),
        mobile_no VARCHAR(255),
        email VARCHAR(255),
        city VARCHAR(255))"""
)
cursor.execute(
    """CREATE TABLE IF NOT EXISTS info(
        name VARCHAR(100),
        designation VARCHAR(50),
        mobileno VARCHAR(40),
        email VARCHAR(200),
        city VARCHAR(300))"""
)

# Sample web commands
default_web = [
    ("youtube", "https://www.youtube.com/"),
    ("google", "https://www.google.com/"),
    ("gmail", "https://mail.google.com/"),
    ("whatsapp", "https://web.whatsapp.com/"),
    ("whatsapp web", "https://web.whatsapp.com/"),
]
cursor.execute("SELECT COUNT(*) FROM web_command")
if cursor.fetchone()[0] == 0:
    cursor.executemany(
        "INSERT INTO web_command VALUES (NULL, ?, ?)",
        default_web,
    )
else:
    for name, url in default_web:
        cursor.execute(
            "SELECT 1 FROM web_command WHERE LOWER(name) = ?", (name.lower(),)
        )
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO web_command VALUES (NULL, ?, ?)", (name, url)
            )

con.commit()
con.close()
print("jarvis.db ready")
