from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                              QLabel, QLineEdit, QPushButton, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_connection

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Wood Shop Manager — Login")
        self.setFixedSize(420, 520)
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a2e;
            }
            QLabel#title {
                color: #e8b86d;
                font-size: 24px;
                font-weight: bold;
            }
            QLabel#subtitle {
                color: #a0a0b0;
                font-size: 13px;
            }
            QLabel#fieldlabel {
                color: #d0d0e0;
                font-size: 13px;
            }
            QLineEdit {
                background-color: #16213e;
                color: #ffffff;
                border: 2px solid #0f3460;
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #e8b86d;
            }
            QPushButton#loginbtn {
                background-color: #e8b86d;
                color: #1a1a2e;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton#loginbtn:hover {
                background-color: #f0c97d;
            }
            QPushButton#loginbtn:pressed {
                background-color: #c9a05d;
            }
        """)
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(50, 60, 50, 60)
        main_layout.setSpacing(16)

        # Title
        title = QLabel("🪵 Wood Shop Manager")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel("Handle All Your Work here!")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignCenter)

        # Divider space
        spacer = QLabel("")
        spacer.setFixedHeight(10)

        # Username
        user_label = QLabel("Username")
        user_label.setObjectName("fieldlabel")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username...")
        self.username_input.setFixedHeight(45)

        # Password
        pass_label = QLabel("Password")
        pass_label.setObjectName("fieldlabel")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password...")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(45)
        self.password_input.returnPressed.connect(self.handle_login)

        # Login Button
        self.login_btn = QPushButton("Login")
        self.login_btn.setObjectName("loginbtn")
        self.login_btn.setFixedHeight(50)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self.handle_login)

        # Default creds hint
        hint = QLabel("Default: admin / 1234")
        hint.setObjectName("subtitle")
        hint.setAlignment(Qt.AlignCenter)

        # Add to layout
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)
        main_layout.addWidget(spacer)
        main_layout.addWidget(user_label)
        main_layout.addWidget(self.username_input)
        main_layout.addWidget(pass_label)
        main_layout.addWidget(self.password_input)
        main_layout.addSpacing(10)
        main_layout.addWidget(self.login_btn)
        main_layout.addSpacing(5)
        main_layout.addWidget(hint)

        self.setLayout(main_layout)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Fill Username And Password Both")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admin WHERE username=? AND password=?", 
                      (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            self.open_dashboard()
        else:
            QMessageBox.critical(self, "Login Failed", 
                                "❌ Error\nInvalid username or password!.")
            self.password_input.clear()
            self.password_input.setFocus()

    def open_dashboard(self):
        from ui.dashboard import DashboardWindow
        self.dashboard = DashboardWindow()
        self.dashboard.show()
        self.close()