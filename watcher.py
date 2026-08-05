from time import sleep

import base64

import winreg as reg

import pygetwindow as gw

import pyperclip

import uiautomation as auto

from cryptography.fernet import Fernet

from cryptography.hazmat.primitives.hashes import SHA256

from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from fetchDomainsAndUsernames import fetchData

from popup import createPopUp, show_alert

from threading import Timer

UUID = None
prev_window = None


def watcher():
    path = reg.HKEY_CURRENT_USER
    UUID= None
    try:
        software = reg.OpenKeyEx(path,'SOFTWARE\\Password Manager')
        UUID = reg.QueryValueEx(software,"__VAULT_UUID__")[0]
        reg.QueryValueEx(software,"Email")[0]
    except:  # noqa: E722
        return
    try:
        active_window = gw.getActiveWindow()
        title_of_active_window = active_window.title.lower().split()
    except Exception:
        return

    login_words = ['login','sign in','signin','log in']
    confidence = 0
    for i in login_words:
        if i in title_of_active_window:
            confidence+=20
            break
    
    try:
        window = auto.GetForegroundControl()
        if window is None:
            return
        names = []
        fields = []
        for control, depth in auto.WalkControl(window, maxDepth=5):
            try:
                name = control.Name
                control_type = control.ControlTypeName

                if name:
                    names.append(name.lower())

                fields.append(control_type)

            except Exception as e:
                print("Skipped invalid control:", e)
                continue
    except Exception as e:  # noqa: BLE001
        print("UI automation scan failed:", e)
        return

    if ("PasswordControl" in fields or "EditControl" in fields) and "ButtonControl" in fields:
        confidence+=20
    found=False
    print(confidence,fields)
    data=[]    
    domain = None
    if confidence==40:
        domains=fetchData(UUID)
        for i in domains:
            for j in title_of_active_window:
                if i.lower()==j.lower():
                    domain = i
                    found=True
                    break
        usernames = []
        passwords = []
        if found:
            for k in domains[domain]:
                usernames.append(k[0])
                passwords.append(k[1])
            data=createPopUp(domain=domain,usernames=usernames)
        if data is None:
            return
        if data is False:
            show_alert("Invalid Password, Try Again")
            return

        salt = data[0]
        password = data[1]
        username = data[2]
        key = PBKDF2HMAC(SHA256(), 32, salt, 1000000)
        key = key.derive(bytes(password.encode()))
        key = base64.urlsafe_b64encode(key)
        cipher = Fernet(key)
        for i in domains[domain]:
            if i[0] == username:
                originalPass = cipher.decrypt(i[1]).decode()
                pyperclip.copy(originalPass)
                show_alert("Password Has Been Copied For 30 seconds")
                def clearClipboard():
                    if pyperclip.paste() == originalPass:
                        pyperclip.copy("")
                Timer(30, clearClipboard, args=[originalPass]).start()
                break


def watch_foreground_window():
    global prev_window

    while True:
        try:
            active_window = gw.getActiveWindow()
        except Exception:
            sleep(1)
            continue

        if active_window is None:
            prev_window = None
            sleep(1)
            continue

        current_key = (
            getattr(active_window, "title", "") or "",
            getattr(active_window, "left", 0),
            getattr(active_window, "top", 0),
        )

        if current_key != prev_window:
            prev_window = current_key
            print("Window Changed")
            watcher()

        sleep(1)


if __name__ == "__main__":
    watch_foreground_window()
