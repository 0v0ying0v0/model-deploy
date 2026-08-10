#!/bin/bash
# 一键启动 vLLM(Qwen2.5-7B) + new-api
# 用法：bash /root/autodl-tmp/start_all.sh
cd /root/autodl-tmp

# 清理可能残留的 vLLM 进程（按端口杀，避免误杀）
fuser -k 8000/tcp 2>/dev/null
sleep 2

# 1. 启动 vLLM（Qwen2.5-7B，含工具调用支持）
nohup python -m vllm.entrypoints.openai.api_server \
  --model /root/autodl-tmp/models/Qwen2.5-7B-Instruct \
  --served-model-name qwen2.5-7b \
  --port 8000 --host 0.0.0.0 \
  --gpu-memory-utilization 0.9 --max-model-len 65536 \
  --enable-auto-tool-choice --tool-call-parser hermes \
  > /root/autodl-tmp/vllm7b.log 2>&1 &
echo "vLLM 已启动 PID: $!"

# 2. 启动 new-api
nohup /root/autodl-tmp/new-api > /root/autodl-tmp/new-api.log 2>&1 &
echo "new-api 已启动 PID: $!"

echo "等待服务就绪..."
sleep 5
echo -n "new-api 3000: "
curl -s --max-time 5 http://127.0.0.1:3000/ -o /dev/null -w '%{http_code}\n' 2>/dev/null || echo "启动中"
