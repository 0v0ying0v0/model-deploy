import sqlite3, json

db = sqlite3.connect("/root/autodl-tmp/one-api.db")
cur = db.cursor()

# 1. 通道 model_mapping：把 deepseek-v4-flash 映射到 qwen2.5-7b
cur.execute("SELECT model_mapping FROM channels WHERE name='vllm-local'")
row = cur.fetchone()
mapping = json.loads(row[0]) if row and row[0] else {}
mapping["deepseek-v4-flash"] = "qwen2.5-7b"
cur.execute(
    "UPDATE channels SET model_mapping=? WHERE name='vllm-local'",
    (json.dumps(mapping),),
)
print("model_mapping:", json.dumps(mapping))

# 2. abilities：给 deepseek-v4-flash 加通道能力（group 是保留字，需反引号）
cur.execute(
    "INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled, priority, weight, tag) VALUES (?,?,?,?,?,?,?)",
    ("default", "deepseek-v4-flash", 1, 1, 0, 0, None),
)
print("已添加 ability: deepseek-v4-flash")

# 3. 定价：给 deepseek-v4-flash 配价格
for key, price in [("ModelPrice", 0.002), ("ModelRatio", 1.0)]:
    cur.execute("SELECT value FROM options WHERE key=?", (key,))
    r = cur.fetchone()
    d = json.loads(r[0]) if r else {}
    d["deepseek-v4-flash"] = price
    cur.execute(
        "INSERT INTO options(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (key, json.dumps(d)),
    )
print("已配置定价")

db.commit()
db.close()
print("完成")
