# setup.py

import os
import subprocess
import winreg


def start_watcher():
    watcher_path = os.path.join(
        os.path.dirname(__file__),
        "watcher.py"
    )

    subprocess.Popen(
        ["python", watcher_path],
        creationflags=subprocess.CREATE_NO_WINDOW
    )


def add_to_startup():
    watcher_path = os.path.join(
        os.path.dirname(__file__),
        "watcher.py"
    )

    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        0,
        winreg.KEY_SET_VALUE
    )

    winreg.SetValueEx(
        key,
        "PasswordManagerWatcher",
        0,
        winreg.REG_SZ,
        f'python "{watcher_path}"'
    )

    winreg.CloseKey(key)


if __name__ == "__main__":
    add_to_startup()
    start_watcher()

    print("Password Manager watcher installed and running.")