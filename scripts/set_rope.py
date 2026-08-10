import json

# 给 Qwen2.5-7B 加 YaRN rope_scaling，把上下文扩展到 65536
path = "/root/autodl-tmp/models/Qwen2.5-7B-Instruct/config.json"
c = json.load(open(path))

c["rope_scaling"] = {
    "type": "yarn",
    "factor": 2.0,
    "original_max_position_embeddings": 32768,
    "beta_fast": 32,
    "beta_slow": 1,
}

json.dump(c, open(path, "w"), ensure_ascii=False, indent=2)
print("config.json 已更新，rope_scaling:", c["rope_scaling"])
