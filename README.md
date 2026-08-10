# H3C GPU 算力平台 · 企业级模型部署项目

让 **5-10 人通过独立 API Key 调用 GPU 算力** 的企业级模型部署项目。

## 项目概览

| 项 | 内容 |
| :--- | :--- |
| 项目目标 | 部署企业级大模型推理平台，支持 5-10 人用 API Key 自主调用算力 |
| 硬件底座 | H3C UniServer R5300 G6，4×NVIDIA L20 48GB（共 192GB） |
| 当前运行环境 | AutoDL 云 GPU（vGPU-32GB，原型/演示/备用） |
| 最终部署环境 | H3C 宿主机（学校局域网，待网线接入） |
| 技术栈 | vLLM + new-api + Qwen2.5-7B |

## 系统架构（一句话版）

```
用户(5-10人) → 独立API Key → new-api(鉴权/额度/路由) → vLLM(推理) → Qwen2.5-7B
```

## 目录结构

```
模型部署/
├── README.md              # 本文件
├── docs/
│   ├── PRD.md             # 产品需求文档
│   ├── ARCHITECTURE.md    # 软件架构文档
│   ├── PROGRESS.md        # 当前进度与里程碑
│   ├── DEPLOY.md          # 部署手册（V0.9）
│   └── PRD-original-v1.md # 原始需求文档（H3C 运维方案）
└── scripts/               # 部署/运维脚本
    ├── start_all.sh       # 一键启动 vLLM + new-api
    ├── sshctl.py          # SSH 远程控制工具
    ├── tunnel.py          # 本地隧道（访问 new-api 控制台）
    ├── patch_vllm.py      # vLLM aimv2 冲突补丁
    ├── configure_newapi.sh# new-api 初始化（管理员/通道/用户）
    ├── configure_users.sh # 批量创建用户
    ├── map_model.py       # 模型映射（deepseek-v4-flash → qwen）
    ├── claude_map.py      # Claude 模型名保险映射
    ├── set_rope.py        # YaRN 上下文扩展
    ├── setquota.py        # 用户额度充值
    ├── getkeys.py         # 读取用户 API Key
    └── dbcheck.sh / dbupdate.py / dbupdate.sh
```

## 关键文档入口

- **产品需求**：[docs/PRD.md](docs/PRD.md)
- **软件架构**：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **当前进度**：[docs/PROGRESS.md](docs/PROGRESS.md)
- **部署手册**：[docs/DEPLOY.md](docs/DEPLOY.md)

## 快速开始（AutoDL 环境）

```bash
# 上传脚本到 AutoDL 后：
bash scripts/start_all.sh          # 一键启动 vLLM + new-api
python scripts/sshctl.py "..."     # SSH 执行远程命令
python scripts/tunnel.py           # 本地隧道，访问 http://localhost:3000
```

## 当前状态

✅ AutoDL 原型全流程跑通（vLLM + new-api + 多用户 API Key）
⏳ H3C 网线接入中（联系网管，预注册 MAC）
