import sys
import winreg as reg

from dotenv import get_key
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from sqlalchemy import create_engine, text

from login import attemptLogin


def show_alert(message):
    alert = QMessageBox()
    alert.setIcon(QMessageBox.Warning)
    alert.setWindowTitle("Alert")
    alert.setText(message)
    alert.exec()

response=None
def close_popup(window):
    window.close()
    app = QApplication.instance()
    if app is not None:
        app.quit()
def verify(username,password):
    global response
    app = QApplication.instance()
    app.quit()
    software = reg.OpenKeyEx(reg.HKEY_CURRENT_USER,'SOFTWARE\\Password Manager')
    EMAIL = reg.QueryValueEx(software,"Email")[0]
    connection = create_engine(get_key('./.env',"USERS_connection_string")).connect()
    query = text(f'SELECT password,salt from "{EMAIL}"')
    data=connection.execute(query).fetchone()
    data = list(data)
    pass_hash = data[0]
    salt = data[1]
    res = attemptLogin(password,pass_hash)
    if res:
        response= [bytes(salt),password,username]
    else:
        response= False
def createPopUp(domain, usernames):
    
    app = QApplication.instance() or QApplication(sys.argv)
    window = QWidget()
    window.setWindowFlags(
        Qt.WindowType.Tool
        | Qt.WindowType.FramelessWindowHint
        | Qt.WindowType.WindowStaysOnTopHint
    )
    window.resize(300, 200)

    layout = QVBoxLayout()

    layout.addWidget(QLabel("🔐 Credentials Available"))
    layout.addWidget(QLabel(domain))
    usernames_box = QComboBox()
    usernames_box.addItems(usernames)
    #323
    layout.addWidget(usernames_box)
    mp_input = QLineEdit()
    mp_input.setPlaceholderText("Enter Master Password")
    mp_input.setEchoMode(QLineEdit.Password)
    layout.addWidget(mp_input)
    verifyButton = QPushButton("Verify And Copy Password")
    verifyButton.clicked.connect(lambda:verifyButton.clicked.connect(lambda: verify(usernames_box.currentText(),mp_input.text())))
    layout.addWidget(verifyButton)
    closePop = QPushButton("Close")
    closePop.clicked.connect(lambda: close_popup(window))
    layout.addWidget(closePop)
    
    window.setLayout(layout)
    window.setStyleSheet("""
        QWidget,QLineEdit {
            background-color: #202020;
            color: white;
            border-radius: 12px;
            font-size: 14px;
        }
        QPushButton {
            background-color: #0078d4;
            padding: 8px;
            border-radius: 6px;
        }

        QPushButton:hover {
            background-color: #3399ff;
        }
        QPushButton:clicked {
            background-color: blueviolet;
        }
    """)

    screen = app.primaryScreen().availableGeometry()
    window.move(
        screen.width() - window.width() - 30,
        screen.height() - window.height() - 50
    )

    window.show()
    app.setQuitOnLastWindowClosed(True)
    app.setStyle("Fusion")
    app.exec()
    global response
    temp = response
    response=None
    return temp
    sys.exit(0)
# def main():
#     app = QApplication.instance() or QApplication(sys.argv)
    
#     return 
