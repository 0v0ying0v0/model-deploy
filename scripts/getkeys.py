import sqlite3

db = sqlite3.connect("/root/autodl-tmp/one-api.db")
cur = db.cursor()
cur.execute(
    "SELECT u.username, t.name, t.key, u.quota FROM tokens t JOIN users u ON t.user_id=u.id"
)
print("=== 所有用户的 API Key ===")
for row in cur.fetchall():
    username, token_name, key, quota = row
    print(f"用户[{username}] token[{token_name}] key: {key}")
db.close()
