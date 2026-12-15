#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Установщик: копирует программу, создаёт ярлыки на рабочем столе и в меню Пуск."""

from __future__ import annotations

import os
import shutil
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox


APP_NAME = "Энергетический расчёт ОС"
EXE_NAME = "OpticalEnergyCalc.exe"


def bundled_exe() -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    candidates = [
        base / EXE_NAME,
        Path(sys.executable).resolve().parent / EXE_NAME,
        Path(__file__).resolve().parents[1] / "dist" / EXE_NAME,
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(f"Не найден {EXE_NAME}")


def install_dir() -> Path:
    return Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "OpticalEnergyCalc"


def desktop_dir() -> Path:
    return Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Desktop"


def start_menu_dir() -> Path:
    return (
        Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming")))
        / "Microsoft"
        / "Windows"
        / "Start Menu"
        / "Programs"
        / "OpticalEnergyCalc"
    )


def create_shortcut(link_path: Path, target: Path) -> None:
    link_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import win32com.client  # type: ignore

        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(str(link_path))
        shortcut.Targetpath = str(target)
        shortcut.WorkingDirectory = str(target.parent)
        shortcut.Description = APP_NAME
        shortcut.save()
        return
    except Exception:
        pass

    import subprocess

    cmd = (
        f"$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut('{link_path}'); "
        f"$s.TargetPath = '{target}'; "
        f"$s.WorkingDirectory = '{target.parent}'; "
        f"$s.Description = '{APP_NAME}'; "
        f"$s.Save()"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
        check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )


def do_install() -> Path:
    src = bundled_exe()
    dest = install_dir()
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / EXE_NAME
    shutil.copy2(src, target)

    create_shortcut(desktop_dir() / f"{APP_NAME}.lnk", target)
    create_shortcut(start_menu_dir() / f"{APP_NAME}.lnk", target)

    uninstall = dest / "uninstall.bat"
    uninstall.write_text(
        "@echo off\r\n"
        f'del /f /q "%USERPROFILE%\\Desktop\\{APP_NAME}.lnk" 2>nul\r\n'
        f'del /f /q "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\OpticalEnergyCalc\\{APP_NAME}.lnk" 2>nul\r\n'
        f'rmdir /s /q "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\OpticalEnergyCalc" 2>nul\r\n'
        "cd /d %TEMP%\r\n"
        f'rmdir /s /q "{dest}"\r\n'
        "echo Программа удалена.\r\n"
        "pause\r\n",
        encoding="utf-8",
    )
    return target


def main() -> None:
    root = tk.Tk()
    root.title("Установка — " + APP_NAME)
    root.geometry("520x280")
    root.resizable(False, False)

    tk.Label(
        root,
        text=APP_NAME,
        font=("Segoe UI", 14, "bold"),
        wraplength=480,
    ).pack(pady=(20, 8))
    tk.Label(
        root,
        text="Программа будет установлена в папку пользователя\n"
        f"{install_dir()}\n\n"
        "На рабочем столе и в меню «Пуск» появятся ярлыки.\n"
        "Python на другом компьютере не нужен.",
        font=("Segoe UI", 10),
        justify="center",
    ).pack(pady=8)

    def on_install() -> None:
        try:
            target = do_install()
            messagebox.showinfo(
                "Готово",
                f"Установка завершена.\n\nФайл:\n{target}\n\n"
                "Запустите программу с рабочего стола.",
            )
            os.startfile(str(target))  # noqa: S606
            root.destroy()
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Ошибка установки", str(exc))

    tk.Button(
        root,
        text="Установить и запустить",
        font=("Segoe UI", 11),
        command=on_install,
        width=28,
        height=2,
    ).pack(pady=18)
    tk.Button(root, text="Отмена", command=root.destroy).pack()
    root.mainloop()


if __name__ == "__main__":
    main()
