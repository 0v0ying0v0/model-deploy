# ============================================================
# 凭据模板：复制本文件为 creds.py 并填入真实值
# creds.py 已被 .gitignore 忽略，不会提交到 git，请勿修改此模板
# ============================================================

# AutoDL SSH 连接信息（示例值，请替换为你的实际信息）
# 注意：AutoDL 实例停止/重启后，主机名和端口可能变化，需在控制台重新获取
AUTODL_HOST = "connect.example.seetacloud.com"   # AutoDL 实例主机名（示例）
AUTODL_PORT = 12345                              # SSH 端口（示例）
AUTODL_USER = "root"                             # SSH 用户
AUTODL_PASSWORD = "在此填入你的AutoDL密码"         # SSH 密码

# new-api 管理员（可选，用于脚本自动化登录）
NEWAPI_BASE = "http://127.0.0.1:3000"
NEWAPI_ADMIN_USER = "root"
NEWAPI_ADMIN_PASSWORD = "在此填入new-api管理员密码"
