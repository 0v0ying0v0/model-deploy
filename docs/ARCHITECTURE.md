# 软件架构文档

## 一、系统架构总览

```
┌─────────────────────────────────────────────────────────────┐
│                         用户层 (5-10人)                        │
│   OpenAI SDK / Anthropic SDK / curl / Claude Code / LLM客户端  │
└───────────────────────────┬─────────────────────────────────┘
                            │  HTTPS/HTTP + 独立 API Key
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      API 管理层 (new-api)                      │
│   端口 3000 · 用户鉴权 · 额度控制 · 用量统计 · 模型路由 · Web管理台 │
│   数据：SQLite (one-api.db)                                   │
└───────────────────────────┬─────────────────────────────────┘
                            │ OpenAI 兼容 (内部)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     推理服务层 (vLLM)                          │
│   端口 8000 · OpenAI兼容API · Anthropic兼容 · 工具调用 · 64K上下文│
└───────────────────────────┬─────────────────────────────────┘
                            │ CUDA
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                        GPU 资源层                              │
│   AutoDL: vGPU-32GB (RTX4080)  |  H3C: 4×L20 48GB (192GB)     │
└─────────────────────────────────────────────────────────────┘
```

## 二、组件说明

### 2.1 vLLM（推理引擎）
- **角色**：把 GPU 算力封装为高性能 OpenAI 兼容 API
- **模型**：Qwen2.5-7B-Instruct（BF16，~15GB 权重）
- **关键启动参数**：
  ```
  --max-model-len 65536               # 64K 上下文（YaRN 扩展）
  --enable-auto-tool-choice           # 启用工具调用
  --tool-call-parser hermes           # 工具解析器（Qwen 兼容）
  --gpu-memory-utilization 0.9        # 显存利用率
  ```
- **模型映射**：通过修改 config.json 增加 YaRN rope_scaling 支持 64K 上下文

### 2.2 new-api（API 管理网关）
- **角色**：用户/API Key/额度/用量 管理，多协议转换
- **数据**：SQLite（`one-api.db`），持久化用户、令牌、通道、定价、能力
- **关键配置**：
  - 通道（Channel）：指向 vLLM，`base_url` 不带 `/v1`
  - 模型映射（model_mapping）：`{"deepseek-v4-flash":"qwen2.5-7b", "claude-sonnet-4-5":"qwen2.5-7b", ...}`
  - 能力表（abilities）：`(group, model, channel_id, enabled)` 决定通道可服务哪些模型
  - 定价（ModelPrice/ModelRatio）：JSON 格式模型→价格

### 2.3 模型映射机制
```
请求模型名 (deepseek-v4-flash / claude-sonnet-4-5 / qwen2.5-7b)
        │
        ▼ new-api 查 abilities 表找可用通道
        ▼ new-api 应用 model_mapping 转换模型名
        ▼ 转发给 vLLM：qwen2.5-7b
```
> 关键点：通道匹配依赖 **abilities 表**（非通道的 models 字段）；改数据库后需重启 new-api 加载。

### 2.4 本地隧道（运维入口）
- `tunnel.py`：将本地 3000 端口 SSH 转发到 AutoDL 的 new-api
- 用途：管理员访问 Web 管理台、调试 API

## 三、数据流

### 正常对话请求
```
用户 → POST {new-api}/v1/chat/completions
    → 鉴权（校验 API Key）→ 检查额度 → 查通道（abilities）→ 模型映射
    → POST {vLLM}/v1/chat/completions → Qwen2.5-7B 推理
    → 扣减额度 → 记录用量 → 返回响应
```

### Anthropic 协议请求（Claude Code）
```
Claude Code → POST {new-api}/v1/messages
    → new-api 转换 Anthropic→OpenAI 格式 → vLLM → 返回
```

## 四、部署环境

| 环境 | 用途 | 配置 |
| :--- | :--- | :--- |
| AutoDL（当前） | 原型/演示/备用 | vGPU-32GB，镜像 PyTorch 2.8，Ubuntu22.04，CUDA12.4 |
| H3C（目标） | 生产 | 4×L20 48GB，Ubuntu 26.04，宿主机直用 GPU |

### 迁移方式
- `one-api.db`（new-api 数据库）可直接拷贝迁移（含用户/Key/通道/定价）
- 需调整：vLLM 模型路径、channel base_url 保持 `localhost:8000`（同机）
- 模型文件放数据盘 `/data/models`

## 五、关键技术决策

1. **vLLM + new-api 双层架构**：vLLM 专注推理，new-api 专注用户/配额管理，职责清晰、可独立替换
2. **SQLite 单文件持久化**：配置一键迁移，无需外部数据库
3. **模型映射应对多客户端**：不同客户端发不同模型名，统一映射到本地模型
4. **YaRN 扩展上下文**：小模型也能满足 agentic 工具的上下文需求
5. **能力表（abilities）驱动路由**：通道与模型的匹配关系独立于通道 models 字段，便于细粒度控制
