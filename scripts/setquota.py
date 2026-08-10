import sqlite3

db = sqlite3.connect("/root/autodl-tmp/one-api.db")
cur = db.cursor()
# 给所有非 root 用户充值（10000000 = $100）
cur.execute("UPDATE users SET quota=10000000 WHERE username != 'root'")
db.commit()
cur.execute("SELECT id, username, quota FROM users")
for r in cur.fetchall():
    print("  ", r)
db.close()
print("充值完成")
