import sqlite3, json

db = sqlite3.connect("/root/autodl-tmp/one-api.db")
cur = db.cursor()

# 要映射到 qwen2.5-7b 的 Claude 模型名（防止 CC Switch 偶尔透传原始名）
claude_models = [
    "claude-sonnet-4-5", "claude-sonnet-4-6", "claude-sonnet-4-7",
    "claude-opus-4-8", "claude-opus-4-7", "claude-opus-4-6",
    "claude-fable-5",
    "claude-haiku-4-5",
    "claude-sonnet-4-5-20251001", "claude-sonnet-4-6-20251001",
    "claude-opus-4-8-20251001",
    "claude-fable-5-20251001",
    "claude-haiku-4-5-20251001",
]

# 1. model_mapping
cur.execute("SELECT model_mapping FROM channels WHERE name='vllm-local'")
row = cur.fetchone()
mapping = json.loads(row[0]) if row and row[0] else {}
for m in claude_models:
    mapping[m] = "qwen2.5-7b"
cur.execute("UPDATE channels SET model_mapping=? WHERE name='vllm-local'", (json.dumps(mapping),))

# 2. abilities
for m in claude_models + ["deepseek-v4-pro"]:
    cur.execute(
        "INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled) VALUES (?,?,?,?)",
        ("default", m, 1, 1),
    )

# 3. pricing
for key in ["ModelPrice", "ModelRatio"]:
    cur.execute("SELECT value FROM options WHERE key=?", (key,))
    d = json.loads(cur.fetchone()[0])
    for m in claude_models + ["deepseek-v4-pro"]:
        d[m] = 0.002 if key == "ModelPrice" else 1.0
    cur.execute(
        "INSERT INTO options(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (key, json.dumps(d)),
    )

db.commit()
db.close()
print(f"已映射 {len(claude_models)+1} 个模型名到 qwen2.5-7b")
