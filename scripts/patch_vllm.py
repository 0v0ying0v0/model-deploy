#!/usr/bin/env python3
"""修复 vLLM 0.9.2 与新版 transformers 的 aimv2 注册冲突。"""
path = "/root/miniconda3/lib/python3.12/site-packages/vllm/transformers_utils/configs/ovis.py"
s = open(path).read()

old = 'AutoConfig.register("aimv2", AIMv2Config)'
new = (
    'try:\n'
    '    AutoConfig.register("aimv2", AIMv2Config)\n'
    'except ValueError:\n'
    '    pass  # transformers 已内置 aimv2，跳过 vLLM 的注册'
)

n = s.count(old)
assert n == 1, f"找到 {n} 处目标代码，期望 1 处"
s = s.replace(old, new)
open(path, "w").write(s)
print("补丁应用成功 ✓")
