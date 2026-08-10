#!/bin/bash
# 批量创建用户并为每个用户生成 API Key
# 依赖：同目录 creds.env（gitignore）中设置 NEWAPI_ADMIN_PASSWORD
BASE=http://127.0.0.1:3000

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$SCRIPT_DIR/creds.env" ] && source "$SCRIPT_DIR/creds.env"
: "${NEWAPI_ADMIN_PASSWORD:?请先在 creds.env 设置 NEWAPI_ADMIN_PASSWORD}"

TOKEN=$(curl -sL -X POST $BASE/api/user/login -H 'Content-Type: application/json' \
  -d "{\"username\":\"root\",\"password\":\"$NEWAPI_ADMIN_PASSWORD\"}" | python3 -c 'import sys,json; print(json.load(sys.stdin)["data"]["access_token"])')
echo "管理员登录 OK"

for u in user1 user2 user3; do
  curl -sL -X POST $BASE/api/user \
    -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    -d "{\"username\":\"$u\",\"password\":\"Pass@$u\",\"display_name\":\"用户$u\",\"quota\":10000000}" > /dev/null
  echo "用户 $u 已创建"
done

for u in user1 user2 user3; do
  UT=$(curl -sL -X POST $BASE/api/user/login -H 'Content-Type: application/json' \
    -d "{\"username\":\"$u\",\"password\":\"Pass@$u\"}" | python3 -c 'import sys,json; print(json.load(sys.stdin)["data"]["access_token"])')
  curl -sL -X POST $BASE/api/token -H "Authorization: Bearer $UT" -H 'Content-Type: application/json' \
    -d '{"name":"默认令牌","expired_time":-1,"remain_quota":0,"unlimited_quota":true,"model_limits_enabled":false}' > /dev/null
  echo "用户 $u 的 API Key 已生成"
done
echo "全部完成"
