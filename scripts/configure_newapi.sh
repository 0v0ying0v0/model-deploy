#!/bin/bash
# new-api 初始化配置：登录管理员 -> 添加 vLLM 通道 -> 创建演示用户
#
# 依赖：同目录 creds.env（gitignore）中设置 NEWAPI_ADMIN_PASSWORD、DEMO_PASSWORD
#   复制 creds.env.example 为 creds.env 并填入真实密码
set -e
BASE=http://127.0.0.1:3000

# 读取本地凭据（不提交到 git）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$SCRIPT_DIR/creds.env" ] && source "$SCRIPT_DIR/creds.env"
: "${NEWAPI_ADMIN_PASSWORD:?请先在 creds.env 设置 NEWAPI_ADMIN_PASSWORD}"
: "${DEMO_PASSWORD:?请先在 creds.env 设置 DEMO_PASSWORD}"

echo "===== 1. 管理员登录 ====="
LOGIN=$(curl -sL -X POST $BASE/api/user/login -H 'Content-Type: application/json' \
  -d "{\"username\":\"root\",\"password\":\"$NEWAPI_ADMIN_PASSWORD\"}")
TOKEN=$(echo "$LOGIN" | python3 -c 'import sys,json; print(json.load(sys.stdin)["data"]["access_token"])' 2>/dev/null)
echo "管理员 JWT: ${TOKEN:0:24}..."

echo ""
echo "===== 2. 添加 vLLM 通道 ====="
CHANNEL=$(curl -sL -X POST $BASE/api/channel \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"mode":"single","channel":{"name":"vllm-local","type":1,"key":"sk-vllm-local","base_url":"http://127.0.0.1:8000","models":"qwen2.5-7b","group":"default","status":1}}')
echo "$CHANNEL"

echo ""
echo "===== 3. 创建演示用户 demo（已存在则跳过） ====="
U=$(curl -sL -X POST $BASE/api/user \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d "{\"username\":\"demo\",\"password\":\"$DEMO_PASSWORD\",\"display_name\":\"演示用户\",\"quota\":500000}")
echo "$U"

echo ""
echo "===== 4. 获取 demo 用户的 API Key ====="
DLOGIN=$(curl -sL -X POST $BASE/api/user/login -H 'Content-Type: application/json' \
  -d "{\"username\":\"demo\",\"password\":\"$DEMO_PASSWORD\"}")
DT=$(echo "$DLOGIN" | python3 -c 'import sys,json; print(json.load(sys.stdin)["data"]["access_token"])' 2>/dev/null)
echo "demo JWT: ${DT:0:24}..."
echo "--- demo 自己的 token 列表 ---"
curl -sL "$BASE/api/token" -H "Authorization: Bearer $DT"
