---
name: gpu-model-platform
description: 企业级 GPU 模型推理平台的完整部署与运维工作流（vLLM + new-api + 多用户 API Key）。当用户需要部署/迁移/排查大模型推理平台、管理 API Key 用户、接入 Claude Code 或处理部署故障时使用。涵盖 AutoDL 原型部署、H3C 生产迁移、模型映射、工具调用、上下文扩展等。
---

# GPU 算力平台部署工作流

部署面向 5-10 人的企业级大模型推理平台：`用户 → new-api(API Key管理) → vLLM(推理) → GPU`。

## 核心架构

- **vLLM**（端口 8000）：推理引擎，OpenAI/Anthropic 兼容 API
- **new-api**（端口 3000）：用户/API Key/额度/用量管理，SQLite 持久化
- **模型**：Qwen2.5 系列（当前 7B，H3C 可升级 32B/72B）

## 部署步骤

### 1. 环境诊断
- 检查 GPU：`nvidia-smi`（驱动/CUDA 可用）
- 检查 Python/CUDA：`torch.cuda.is_available()`
- 若 vLLM 已装：`python -c "import vllm; print(vllm.__version__)"`

### 2. 安装 vLLM（如未安装）
```bash
# 必须锁定 transformers<5（vLLM 0.9.x 与 transformers 5.x 有 aimv2 冲突）
pip install "vllm>=0.9,<0.10" "transformers>=4.51.1,<5" "huggingface-hub>=0.34,<1.0"
```
- 若报 `aimv2 already used by a Transformers config`：运行 `scripts/patch_vllm.py` 打补丁
- 国内下载模型：ModelScope（`from modelscope import snapshot_download`），勿用 hf-mirror 的 Xet

### 3. 下载模型
```python
from modelscope import snapshot_download
snapshot_download("Qwen/Qwen2.5-7B-Instruct", local_dir="/root/autodl-tmp/models/Qwen2.5-7B-Instruct")
```

### 4. 启动 vLLM（关键参数）
```bash
python -m vllm.entrypoints.openai.api_server \
  --model <模型路径> --served-model-name qwen2.5-7b \
  --port 8000 --host 0.0.0.0 \
  --gpu-memory-utilization 0.9 \
  --max-model-len 65536 \
  --enable-auto-tool-choice --tool-call-parser hermes
```
- **64K 上下文**：需给模型 config.json 加 YaRN rope_scaling（`scripts/set_rope.py`）
- **工具调用**：必须加 `--enable-auto-tool-choice --tool-call-parser hermes`，否则 Claude Code 请求报 400

### 5. 部署 new-api
- 二进制方式（推荐）：下载 release 二进制，`chmod +x` 后 `nohup ./new-api &`
- 首次启动后用 `/api/setup` 初始化管理员（字段：`username/password/confirmPassword`）
- 默认端口 3000，SQLite 文件为 `one-api.db`

### 6. 配置 new-api（关键步骤，易踩坑）
1. **登录拿 JWT**：`POST /api/user/login`
2. **添加通道**：`POST /api/channel`，body 必须嵌套 + mode：
   ```json
   {"mode":"single","channel":{"name":"vllm","type":1,"key":"dummy","base_url":"http://127.0.0.1:8000","models":"qwen2.5-7b","group":"default","status":1}}
   ```
   > base_url **不带** `/v1`（new-api 自动补）
3. **模型匹配靠 abilities 表**（非通道 models 字段）：直接改库需插入
   ```sql
   INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled) VALUES ('default','<模型名>',1,1);
   ```
   > `group` 是 SQL 保留字，必须反引号
4. **定价**：options 表加 `ModelPrice`/`ModelRatio`（JSON：`{"<模型>": 0.002}`）
5. **模型映射**（多客户端模型名）：通道 `model_mapping` 字段 `{"deepseek-v4-flash":"qwen2.5-7b", "claude-sonnet-4-5":"qwen2.5-7b"}` + abilities 同步
6. **改库后必须重启 new-api** 才能生效

### 7. 创建用户 + API Key
- 创建用户：`POST /api/user`（quota 字段不生效，需直接改库 `UPDATE users SET quota=...`）
- 创建 Key：`POST /api/token`（完整 key 只在创建时返回，或从 DB `tokens` 表读）

### 8. 访问接入
- 本地隧道：`python scripts/tunnel.py` → `http://localhost:3000`
- **Claude Code 接入**（CC Switch）：Anthropic 协议 `ANTHROPIC_BASE_URL=http://localhost:3000`，模型名映射到本地模型

## 故障排查速查

| 症状 | 根因 | 修复 |
| :--- | :--- | :--- |
| `aimv2 already used` | transformers 5.x 冲突 | 降级 transformers<5 + patch_vllm.py |
| `channel cannot be empty` | 通道请求缺嵌套/mode | `{"mode":"single","channel":{...}}` |
| 通道不认模型 | abilities 表缺记录 | 插入 abilities（group 用反引号） |
| 双 `/v1/v1` 路径 | base_url 多写 /v1 | base_url 用 `http://host:8000` |
| `auto tool choice requires...` | vLLM 未开工具参数 | 加 `--enable-auto-tool-choice --tool-call-parser hermes` |
| `not a multimodal model` | 请求带图但模型纯文本 | 开新会话清图 / 换 VL 模型 |
| 上下文超限 | max-model-len 太小 | YaRN 扩展 + `--max-model-len 65536` |
| 无可用通道 | 模型名未映射/无 ability | 加模型映射 + abilities |
| pkill 杀不掉 vLLM | pkill -f 匹配自身 | `nvidia-smi` 查 PID 或 `pkill -f 'openai[.]api_server'` |

## 安全规范
- 所有凭据放 gitignore 的 `creds.py` / `creds.env`，脚本从环境读取
- 绝不把 SSH 密码、API Key、管理密码写入提交到 git 的文件
