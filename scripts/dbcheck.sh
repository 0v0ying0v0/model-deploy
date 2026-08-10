#!/bin/bash
python3 <<'PYEOF'
import sqlite3
db = sqlite3.connect('/root/autodl-tmp/one-api.db')
cur = db.cursor()

print("=== abilities 表结构 ===")
cur.execute("PRAGMA table_info(abilities)")
cols = [r[1] for r in cur.fetchall()]
print(" ", cols)

print("=== abilities 当前内容 ===")
cur.execute("SELECT * FROM abilities")
rows = cur.fetchall()
for r in rows:
    print("  ", dict(zip(cols, r)))
if not rows:
    print("  (空)")

db.close()
PYEOF
