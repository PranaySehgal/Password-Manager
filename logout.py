import winreg as reg
def logout():
    path = reg.HKEY_CURRENT_USER
    reg.DeleteKey(path,"SOFTWARE\\Password Manager")
    