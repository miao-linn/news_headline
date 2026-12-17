#!/usr/bin/env python3
"""一键同时启动后端 (FastAPI) 与前端 (Vite)，按 Ctrl+C 一键全部停止。

用法：
    uv run dev.py                  # 默认启动原版后端 (8000) + 前端 (5173)
    uv run dev.py --port 8001      # 指定后端端口
    uv run dev.py --refactored     # 启动重构版后端 (news_headline_backend_refactored)
    python dev.py                  # 直接用系统 Python 运行也可以
"""

from __future__ import annotations

import argparse
import ctypes
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parent
IS_WINDOWS = os.name == "nt"

# ANSI 颜色
CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
DIM = "\033[2m"
RESET = "\033[0m"


def enable_windows_ansi() -> None:
    """在 Windows 控制台启用 ANSI 颜色支持，并将标准输出设为 UTF-8"""
    if not IS_WINDOWS:
        return
    windll = getattr(ctypes, "windll", None)
    if windll is not None:
        kernel32 = windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def is_port_in_use(port: int) -> bool:
    for host in ("127.0.0.1", "::1"):
        family = socket.AF_INET6 if ":" in host else socket.AF_INET
        try:
            with socket.socket(family, socket.SOCK_STREAM) as sock:
                sock.settimeout(0.3)
                if sock.connect_ex((host, port)) == 0:
                    return True
        except OSError:
            continue
    return False


def stream_output(proc: subprocess.Popen[str], prefix: str, color: str) -> None:
    assert proc.stdout is not None
    for line in proc.stdout:
        print(f"{color}[{prefix}]{RESET} {line}", end="", flush=True)


def kill_process_tree(proc: subprocess.Popen[str]) -> None:
    """彻底结束子进程及其所有孙进程，避免 Windows 下残留 node/uvicorn"""
    if proc.poll() is not None:
        return
    if IS_WINDOWS:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except ProcessLookupError:
                pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="一键启动新闻头条前后端开发服务器")
    parser.add_argument("--port", type=int, default=8000, help="后端监听端口（默认 8000）")
    parser.add_argument(
        "--refactored",
        action="store_true",
        help="使用重构版后端（news_headline_backend_refactored）",
    )
    return parser.parse_args()


def main() -> int:
    enable_windows_ansi()
    args = parse_args()

    backend_name = "news_headline_backend_refactored" if args.refactored else "news_headline_backend"
    backend_dir = ROOT / backend_name
    frontend_dir = ROOT / "news_headline_fontend"

    uv_bin = shutil.which("uv")
    npm_bin = shutil.which("npm.cmd" if IS_WINDOWS else "npm")

    if not uv_bin:
        print(f"{RED}找不到 uv，请先安装：pip install uv{RESET}")
        return 1
    if not npm_bin:
        print(f"{RED}找不到 npm，请先安装 Node.js{RESET}")
        return 1
    if not (backend_dir / "pyproject.toml").exists():
        print(f"{RED}后端目录不存在或缺少 pyproject.toml：{backend_dir}{RESET}")
        return 1
    if not (frontend_dir / "package.json").exists():
        print(f"{RED}前端目录不存在或缺少 package.json：{frontend_dir}{RESET}")
        return 1
    if is_port_in_use(args.port):
        print(f"{RED}端口 {args.port} 已被占用，请换一个端口：uv run dev.py --port 8001{RESET}")
        return 1

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["FORCE_COLOR"] = "1"

    popen_kwargs: dict = {
        "stdout": subprocess.PIPE,
        "stderr": subprocess.STDOUT,
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
        "bufsize": 1,
        "env": env,
    }
    if IS_WINDOWS:
        popen_kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        popen_kwargs["start_new_session"] = True

    backend_cmd = [
        uv_bin, "run", "uvicorn", "main:app",
        "--reload", "--app-dir", "src", "--port", str(args.port),
    ]
    frontend_cmd = [npm_bin, "run", "dev"]

    print(f"{DIM}启动后端 ({backend_name}) -> http://127.0.0.1:{args.port} (文档 /docs){RESET}")
    print(f"{DIM}启动前端 (Vite) -> http://localhost:5173{RESET}")
    print(f"{DIM}按 Ctrl+C 同时停止前后端{RESET}\n")

    backend_proc = subprocess.Popen(backend_cmd, cwd=backend_dir, **popen_kwargs)
    frontend_proc = subprocess.Popen(frontend_cmd, cwd=frontend_dir, **popen_kwargs)
    procs = [("API", backend_proc), ("WEB", frontend_proc)]

    threads = [
        threading.Thread(target=stream_output, args=(backend_proc, "API", CYAN), daemon=True),
        threading.Thread(target=stream_output, args=(frontend_proc, "WEB", GREEN), daemon=True),
    ]
    for t in threads:
        t.start()

    try:
        while True:
            for name, proc in procs:
                code = proc.poll()
                if code is not None:
                    print(f"\n{YELLOW}[{name}] 已退出（退出码 {code}），正在停止另一个服务...{RESET}")
                    return code
            time.sleep(0.3)
    except KeyboardInterrupt:
        print(f"\n{YELLOW}收到 Ctrl+C，正在停止前后端服务...{RESET}")
        return 0
    finally:
        for _, proc in procs:
            kill_process_tree(proc)
        print(f"{GREEN}已全部停止。{RESET}")


if __name__ == "__main__":
    raise SystemExit(main())
