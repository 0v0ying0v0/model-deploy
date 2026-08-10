# H3C R5300 G6 算力平台部署手册（V0.9）

> 目标：让 5-10 人通过内网 + 独立 API Key 调用 GPU 算力
> 硬件：H3C R5300 G6，4×NVIDIA L20 48GB（共 192GB）
> 系统：Ubuntu 26.04 桌面版（保留现状，不再重装）
> 网络：固定 IP 10.231.32.176/24，网关 10.231.32.254，DNS 210.26.24.1/210.26.24.2

---

## 阶段 0：物理网线接入（当前卡点）

**根因**：系统 6 个网卡全部 `NO-CARRIER`（无网线信号），非 DNS/配置问题。
**动作**：联系网管，将学校交换机网线插入服务器背面任一**千兆口**（ens5f0~f3），并启用交换机端口。
**验证**：`ip link show` 出现 `LOWER_UP` 即链路通畅。

## 阶段 1：网络配置 + SSH 通道

```bash
nmcli con show                                   # 找有线连接名
sudo nmcli con mod "Wired connection 1" ipv4.method manual \
  ipv4.addresses 10.231.32.176/24 ipv4.gateway 10.231.32.254 \
  ipv4.dns "210.26.24.1,210.26.24.2"
sudo nmcli con up "Wired connection 1"
# 验证：ping 网关 → ping 223.5.5.5 → nslookup → sudo apt update
sudo apt install -y openssh-server && sudo systemctl enable --now ssh
```

之后从本地电脑 `ssh root@10.231.32.176` 接管，全程远程执行。

## 阶段 2：GPU 算力底座（4×L20 识别）

1. 禁用开源 nouveau 驱动（写入 blacklist，`update-initramfs` 后重启）
2. 安装 NVIDIA 官方驱动（apt 或 runfile，L20 需要 ≥550；验证 `nvidia-smi` 显示 4 块卡）
3. 安装 CUDA Toolkit 12.x + cuDNN，配置环境变量（`nvcc -V` 验证）
4. 验证 PyTorch 可调用 CUDA

## 阶段 3：模型存储规划

- 将 447GB 的 `sda` 格式化挂载为 `/data`，创建 `/data/models` 存模型，系统盘与数据盘隔离。

## 阶段 4：推理服务 + API 管理

1. 安装 Miniconda，创建 Python 3.11 环境；pip 配置国内镜像源
2. 安装 vLLM（OpenAI 兼容推理框架）
3. 拉取 7B 级模型（如 Qwen2.5-7B-Instruct）到 `/data/models`
4. 部署 new-api（用户/API Key/额度/限流管理，Web 控制台）
5. vLLM 启动（0.0.0.0:8000），new-api 配置转发到 vLLM

## 阶段 5：用户接入与验收

1. new-api 中创建 5-10 个用户，各签发独立 API Key
2. 用户通过内网 `http://10.231.32.176:<端口>/v1/chat/completions` 调用
3. 验收：多用户并发调用、额度控制、日志与用量统计正常

---

### 架构示意
```
[5-10 位用户] → new-api（API Key/额度/限流） → vLLM（4×L20 并行） → 模型
```

### 备选/注意
- 若学校 DHCP，可让网管提供；本手册按固定 IP 配置
- new-api 也支持 Docker 部署（本地已装 Docker Desktop，可先在服务器装 Docker）
- 大模型阶段如需升级到 32B/72B，4×L20 张量并行可支撑，本手册先跑通 7B
