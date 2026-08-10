# 当前进度与里程碑

> 更新日期：2026-08-10

## 一、总体状态

```
██ 环境诊断与恢复  ████████  100%   ✅ 已完成
██ AutoDL 原型部署 ████████  100%   ✅ 已完成并验证
██ CC Switch 对接  ████████  100%   ✅ 已完成
██ H3C 生产部署    ██░░░░░░   15%   ⏳ 等待网线
██ 用户上线运营    █░░░░░░░    5%   ⏳ 待 H3C 就绪
```

## 二、已完成 ✅

### 阶段 1：环境诊断与恢复
- [x] 确认 H3C 服务器环境干净（单系统 Ubuntu 26.04，无残留系统/虚拟机）
- [x] 排除"两个 Ubuntu 系统"误解（实为覆盖安装未生效，仅一套系统）
- [x] 诊断 H3C 无网络根因（6 网卡全部 NO-CARRIER，物理网线缺失）
- [x] 定位学校虚拟化平台无 GPU，确认不可作为算力部署目标

### 阶段 2：AutoDL 原型部署
- [x] AutoDL 实例就绪（vGPU-32GB/RTX4080，CUDA 可用）
- [x] vLLM 0.9.2 安装
  - [x] 解决 transformers 5.x 与 vLLM 的 aimv2 冲突（降级 4.57.6 + 补丁）
  - [x] 启用工具调用（`--enable-auto-tool-choice --tool-call-parser hermes`）
  - [x] YaRN 扩展至 64K 上下文
- [x] Qwen2.5-7B-Instruct 模型下载（ModelScope，14.6GB）
- [x] new-api v1.0.0-rc.24 部署
  - [x] 管理员初始化（/api/setup）
  - [x] 通道配置（指向 vLLM，base_url 不带 /v1）
  - [x] 模型定价（ModelPrice/ModelRatio）
  - [x] 能力表（abilities）修复通道匹配
  - [x] 模型映射（deepseek-v4-flash + 14 个 Claude 模型名 → qwen2.5-7b）
- [x] 多用户验证：demo/user1/user2/user3 独立 API Key 调用成功
- [x] 全链路验收：OpenAI API / Anthropic API / 工具调用 / 64K 上下文 / 鉴权拒绝 / 额度控制

### 阶段 3：CC Switch 对接
- [x] 确认 new-api 支持 Anthropic 协议（/v1/messages）
- [x] CC Switch 本地测试供应商配置（指向 localhost:3000）
- [x] 修复工具调用 400 错误（vLLM 加工具参数）
- [x] 修复上下文超限（YaRN 64K）
- [x] 修复模型名不识别（模型映射）
- [x] Claude Code 全流程跑通

## 三、进行中 ⏳

### 阶段 4：H3C 生产部署（待网线）
- [ ] 催学校网管插业务网线（已提供 6 个网卡 MAC 供预注册）
- [ ] 网络配置（固定 IP 10.231.32.176/24，网关 10.231.32.254，DNS 210.26.24.1/2）
- [ ] 安装 openssh-server，建立 SSH 通道
- [ ] 安装 NVIDIA 驱动 + CUDA（L20 适配）
- [ ] 部署 Miniconda + vLLM
- [ ] 挂载 sda（447GB）为 /data，存储模型
- [ ] 迁移 new-api 配置（one-api.db）
- [ ] 学校局域网 5-10 人访问验收

## 四、待决策事项

| 事项 | 说明 |
| :--- | :--- |
| 学校虚拟化平台 GPU 能力 | 询问管理员是否可开 GPU 直通/vGPU |
| 模型升级 | H3C 上线后可部署 Qwen2.5-72B / Qwen3-32B |
| 大并发优化 | 长上下文限制并发，需控制或换大模型 |

## 五、踩坑记录（重要沉淀）

| 问题 | 根因 | 解决方案 |
| :--- | :--- | :--- |
| vLLM 启动报 aimv2 冲突 | transformers 5.x 内置 aimv2 与 vLLM 冲突 | 降级 transformers 4.57.6 + 补丁 ovis.py |
| 模型下载 401 | hf-mirror Xet 协议问题 | 改用 ModelScope 下载 |
| 通道创建报"channel cannot be empty" | new-api 需要嵌套格式 | `{"mode":"single","channel":{...}}` |
| 通道 307 重定向 | Gin 尾部斜杠 | curl 加 `-L` |
| 通道不认新模型 | 通道匹配靠 abilities 表非 models 字段 | 给 abilities 表插入记录（group 需反引号） |
| base_url 双 /v1 | 手动加了 /v1 | base_url 设为 `http://127.0.0.1:8000` |
| 工具调用 400 | vLLM 未开工具支持 | 加 `--enable-auto-tool-choice --tool-call-parser hermes` |
| 上下文超限 | max-model-len 16384 过小 | YaRN 扩展至 65536 |
| pkill 自杀 | pkill -f 匹配自身命令 | 用 nvidia-smi 找 PID 或 `openai[.]api_server` 规避 |
| sshctl 丢输出 | 快速命令输出竞态 | 退出后加收尾 drain |
| SSH 丢失 stderr | 只读 stdout | 合并读取 recv_stderr |
| AutoDL 实例重启丢服务 | nohup 不跨重启 | 一键启动脚本 + 建议开机自启 |
