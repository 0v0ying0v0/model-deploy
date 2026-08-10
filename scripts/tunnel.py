#!/usr/bin/env python3
"""SSH 隧道：把本地 3000 端口转发到 AutoDL 的 3000 端口（new-api）。"""
import paramiko
import socket
import threading

# 凭据从 creds.py 读取（该文件已被 .gitignore 忽略，不会提交）
from creds import (
    AUTODL_HOST as HOST,
    AUTODL_PORT as PORT,
    AUTODL_USER as USER,
    AUTODL_PASSWORD as PASSWORD,
)

LOCAL_PORT = 3000
REMOTE_HOST = "127.0.0.1"
REMOTE_PORT = 3000


def pump(src, dst):
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except Exception:
        pass
    finally:
        try:
            dst.close()
        except Exception:
            pass


def handle(client_conn, transport):
    try:
        chan = transport.open_channel("direct-tcpip", (REMOTE_HOST, REMOTE_PORT), client_conn.getpeername())
    except Exception:
        client_conn.close()
        return
    t1 = threading.Thread(target=pump, args=(client_conn, chan), daemon=True)
    t2 = threading.Thread(target=pump, args=(chan, client_conn), daemon=True)
    t1.start()
    t2.start()


def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=30)
    client.get_transport().set_keepalive(30)
    transport = client.get_transport()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", LOCAL_PORT))
    server.listen(100)
    print("隧道就绪: http://127.0.0.1:%d -> %s:%d" % (LOCAL_PORT, REMOTE_HOST, REMOTE_PORT), flush=True)
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle, args=(conn, transport), daemon=True).start()


if __name__ == "__main__":
    main()
