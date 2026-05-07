#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台代理 / Clash(Mihomo) 状态速查（macOS + Windows）。
用法:
  python3 check-proxy-status.py
  # Windows: py check-proxy-status.py
"""

from __future__ import annotations

import os
import platform
import re
import shutil
import socket
import subprocess
import sys
from typing import List, Sequence, Tuple


PORT = 7890
KEYWORDS = ("mihomo", "clash", "ClashMac", "clash-verge", "verge-mihomo", "sing-box")


def _run(
    args: Sequence[str],
    *,
    shell: bool = False,
    timeout: float = 12.0,
) -> Tuple[int, str, str]:
    try:
        p = subprocess.run(
            args,
            shell=shell,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return p.returncode, p.stdout or "", p.stderr or ""
    except FileNotFoundError:
        return 127, "", f"command not found: {args[0] if args else ''}"
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"


def _section(title: str) -> None:
    print()
    print(f"── {title} " + "─" * max(0, 56 - len(title)))


def check_listen_localhost(port: int) -> None:
    """尝试连接本机端口，粗略判断是否有进程在监听（不替代原生命令）。"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(0.8)
    try:
        sock.connect(("127.0.0.1", port))
        print(f"127.0.0.1:{port}  ✓ TCP 可连接（通常表示有服务在监听）")
    except ConnectionRefusedError:
        print(f"127.0.0.1:{port}  ✗ 连接被拒绝（多半未监听或仅 UDP）")
    except OSError as e:
        print(f"127.0.0.1:{port}  ? 探测异常: {e}")
    finally:
        sock.close()


def env_proxy_snapshot() -> None:
    keys = (
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "ALL_PROXY",
        "http_proxy",
        "https_proxy",
        "all_proxy",
        "NO_PROXY",
        "no_proxy",
    )
    found = False
    for k in keys:
        v = os.environ.get(k)
        if v:
            found = True
            print(f"{k}={v}")
    if not found:
        print("未设置常见 *_proxy 环境变量（CLI 工具可能不走系统代理）")


def windows_netstat_port() -> None:
    """netstat 中带 :PORT 的 TCP 行（含 LISTENING / ESTABLISHED）。"""
    code, out, err = _run(
        ["cmd", "/c", f"netstat -ano -p tcp | findstr :{PORT}"],
        shell=False,
    )
    if out.strip():
        print(out.rstrip())
    else:
        print(f"未在 netstat 中发现 :{PORT} 相关 TCP 条目")
    if err.strip() and code not in (0, 1):
        print(err.rstrip(), file=sys.stderr)


def windows_matching_processes() -> None:
    code2, out2, _ = _run(["cmd", "/c", "tasklist"], shell=False)
    if code2 != 0 or not out2.strip():
        print("无法获取 tasklist 输出")
        return
    hits: List[str] = []
    for line in out2.splitlines():
        l = line.lower()
        if any(k.lower() in l for k in KEYWORDS):
            hits.append(line.rstrip())
    if hits:
        print("\n".join(hits))
    else:
        print("未发现名称含 mihomo / clash / sing-box 等的进程（仍可能被任务管理器截断名称）")


def unix_port_lsof() -> None:
    lsof = shutil.which("lsof")
    if not lsof:
        print("未找到 lsof，跳过端口详情（可用 netstat/ss 自行查看）")
        return
    code, out, err = _run([lsof, "-nP", f"-iTCP:{PORT}", "-sTCP:LISTEN"])
    if out.strip():
        print("LISTEN:")
        print(out.rstrip())
    code2, out2, _ = _run([lsof, "-nP", f"-iTCP:{PORT}"])
    if out2.strip():
        print()
        print("该端口相关 TCP（含已建立连接）:")
        print(out2.rstrip())
    if not out.strip() and not out2.strip():
        print(f"未发现 TCP :{PORT} 的使用记录")
    if err.strip() and code not in (0, 1):
        print(err.rstrip(), file=sys.stderr)


def unix_ps_grep() -> None:
    # macOS / Linux 通用 ps
    code, out, err = _run(["ps", "aux"])
    if code != 0:
        print(f"ps 失败: {err.strip() or code}")
        return
    patterns = [re.compile(re.escape(k), re.I) for k in KEYWORDS]
    hits: List[str] = []
    for line in out.splitlines():
        if any(p.search(line) for p in patterns):
            hits.append(line.rstrip())
    if hits:
        print("\n".join(hits))
    else:
        print("未发现 ps 中含 mihomo / clash / sing-box 等的进程行")


def macos_proxy_prefs() -> None:
    if platform.system() != "Darwin":
        return
    net = shutil.which("networksetup")
    if not net:
        print("未找到 networksetup")
        return
    code, out, _ = _run([net, "-listallnetworkservices"])
    if code != 0 or not out.strip():
        print("无法枚举网络服务")
        return
    services = [
        s.strip()
        for s in out.splitlines()[1:]
        if s.strip() and not s.strip().startswith("*")
    ]
    print("系统「网页代理 / 安全网页代理」状态（按常见顺序尝试 Wi-Fi / Ethernet）:")
    preferred = ["Wi-Fi", "Ethernet", "USB 10/100/1000 LAN"]
    seen = set()
    to_check: List[str] = []
    for name in preferred:
        if name in services:
            to_check.append(name)
            seen.add(name)
    for s in services:
        if s not in seen:
            to_check.append(s)
            if len(to_check) >= 4:
                break
    for svc in to_check[:3]:
        print(f"\n▸ {svc}")
        for kind in ("webproxy", "securewebproxy"):
            c2, o2, _ = _run([net, f"-get{kind}", svc])
            if o2.strip():
                print(o2.rstrip())


def main() -> int:
    sys_name = platform.system()
    print(f"主机: {platform.node()}  |  系统: {sys_name} {platform.release()}  |  Python: {sys.version.split()[0]}")
    print(f"检查端口: {PORT}  |  关键词: {', '.join(KEYWORDS)}")

    _section("环境变量代理")
    env_proxy_snapshot()

    _section(f"端口 {PORT}（本机探测）")
    check_listen_localhost(PORT)

    _section(f"端口 {PORT}（系统详情）")
    if sys_name == "Windows":
        windows_netstat_port()
    else:
        unix_port_lsof()

    _section("相关进程")
    if sys_name == "Windows":
        windows_matching_processes()
    else:
        unix_ps_grep()

    if sys_name == "Darwin":
        _section("macOS 系统代理（networksetup）")
        macos_proxy_prefs()

    print()
    print("── 完成 ──")
    print("提示: 若 7890 无监听，可在客户端重启内核；若端口冲突，结束多余 mihomo/Clash 后再开。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
