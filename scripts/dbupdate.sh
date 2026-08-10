#!/bin/bash
python3 <<'PYEOF'
import sqlite3, traceback
try:
    db = sqlite3.connect('/root/autodl-tmp/one-api.db', timeout=15)
    cur = db.cursor()
    cur.execute("INSERT OR IGNORE INTO abilities (group, model, channel_id, enabled, priority, weight, tag) VALUES (?,?,?,?,?,?,?)",
                ('default', 'qwen2.5-7b', 1, 1, 0, 0, None))
    db.commit()
    print("INSERT OK")
    cur.execute("SELECT group, model, enabled, channel_id FROM abilities")
    for r in cur.fetchall():
        print("  ", r)
    db.close()
except Exception:
    traceback.print_exc()
PYEOF
