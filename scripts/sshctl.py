#!/usr/bin/env python3
"""AutoDL SSH 控制器 — 在 AutoDL 实例上执行命令并返回输出。

用法:
    python sshctl.py <命令>            # 执行单条命令
    python sshctl.py "cmd1 && cmd2"    # 执行复合命令
"""
import paramiko
import socket
import sys
import time
import re

# 凭据从 creds.py 读取（该文件已被 .gitignore 忽略，不会提交）
from creds import (
    AUTODL_HOST as HOST,
    AUTODL_PORT as PORT,
    AUTODL_USER as USER,
    AUTODL_PASSWORD as PASSWORD,
)

# 每条命令前自动注入的初始化（激活 AutoDL 的 miniconda，配置国内 HF 镜像）
INIT = (
    "export PATH=/root/miniconda3/bin:$PATH && "
    "source /root/miniconda3/etc/profile.d/conda.sh && "
    "export HF_ENDPOINT=https://hf-mirror.com && "
    "export HF_HUB_DISABLE_XET=1 && "
)


def _clean(raw: bytes) -> str:
    s = raw.decode("utf-8", errors="replace")
    s = re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", s)   # 去掉 ANSI 颜色码
    s = s.replace("\r", "")
    return s.strip()


def run(cmd: str, timeout: int = 1800) -> tuple:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USER, password=PASSWORD,
                   timeout=30, banner_timeout=30)
    client.get_transport().set_keepalive(30)
    chan = client.get_transport().open_session()
    chan.settimeout(5)
    chan.exec_command(INIT + cmd)
    out = b""
    start = time.time()
    def _drain():
        """读取 stdout + stderr 的所有可用数据。"""
        buf = b""
        while True:
            got = False
            if chan.recv_ready():
                buf += chan.recv(65536)
                got = True
            if chan.recv_stderr_ready():
                buf += chan.recv_stderr(65536)
                got = True
            if not got:
                break
        return buf

    while time.time() - start < timeout:
        out += _drain()
        if chan.exit_status_ready():
            # 进程已退出，稍等片刻收尾残留输出
            time.sleep(0.5)
            out += _drain()
            break
        time.sleep(0.2)
    else:
        chan.close()
        client.close()
        return -1, _clean(out) + "\n[!!] 命令超时(%ss)" % timeout
    status = chan.recv_exit_status()
    client.close()
    return status, _clean(out)


def upload(local_path: str, remote_path: str, timeout: int = 900) -> int:
    """通过 SFTP 上传本地文件到服务器。"""
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USER, password=PASSWORD,
                   timeout=30, banner_timeout=30)
    client.get_transport().set_keepalive(30)
    sftp = client.open_sftp()
    sftp.put(local_path, remote_path)
    sftp.close()
    client.close()
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) >= 1 and args[0] == "--upload":
        if len(args) != 3:
            sys.exit("usage: python sshctl.py --upload <本地文件> <远程路径>")
        upload(args[1], args[2])
        print("上传完成 ✓")
        sys.exit(0)
    cmd = " ".join(args)
    if not cmd:
        sys.exit("usage: python sshctl.py <command>")
    status, out = run(cmd)
    print(out)
    sys.exit(0 if status == 0 else 1)
