#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Локальный сайт расчёта: открывается в браузере этого компьютера и других устройств в той же сети."""

from __future__ import annotations

import socket
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
PORT = 8765


def lan_ip() -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def refresh_catalog() -> None:
    src = ROOT / "data" / "optopairs.json"
    payload = "window.CATALOG = " + src.read_text(encoding="utf-8").lstrip("\ufeff") + ";"
    (WEB / "catalog.js").write_text(payload, encoding="utf-8")
    (WEB / "optopairs.json").write_text(src.read_text(encoding="utf-8"), encoding="utf-8")


def main() -> None:
    refresh_catalog()
    handler = partial(SimpleHTTPRequestHandler, directory=str(WEB))
    server = ThreadingHTTPServer(("0.0.0.0", PORT), handler)
    ip = lan_ip()
    print(f"На этом компьютере: http://127.0.0.1:{PORT}")
    print(f"На телефоне или планшете в той же сети Wi-Fi: http://{ip}:{PORT}")
    print("Окно можно закрыть, когда сайт больше не нужен.")
    server.serve_forever()


if __name__ == "__main__":
    main()
