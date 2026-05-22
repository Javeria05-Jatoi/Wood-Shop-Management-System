import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QMainWindow, QWidget, QLabel,
                              QPushButton, QVBoxLayout, QHBoxLayout,
                              QFrame, QGridLayout, QDialog, QFormLayout,
                              QLineEdit, QMessageBox)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
import database

class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Wood Shop Manager — Dashboard")
        self.setMinimumSize(900, 600)
        self.setStyleSheet("background-color: #1e1e2e;")
        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Top navbar
        navbar = QFrame()
        navbar.setFixedHeight(60)
        navbar.setStyleSheet("background-color: #12121f; border-bottom: 2px solid #f5a623;")
        nav_layout = QHBoxLayout(navbar)
        nav_layout.setContentsMargins(20, 0, 20, 0)

        shop_title = QLabel("🪵 Wood Shop Manager")
        shop_title.setFont(QFont("Arial", 16, QFont.Bold))
        shop_title.setStyleSheet("color: #f5a623;")

        today = QDate.currentDate().toString("dddd, dd MMM yyyy")
        date_label = QLabel(today)
        date_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")

        change_pass_btn = QPushButton("Change Password")
        change_pass_btn.setFixedSize(130, 32)
        change_pass_btn.setStyleSheet("""
            QPushButton {
                background-color: #4cc9f0;
                color: #1e1e2e;
                border-radius: 5px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover { background-color: #3ab8df; }
        """)
        change_pass_btn.clicked.connect(self.change_password)

        logout_btn = QPushButton("Logout")
        logout_btn.setFixedSize(80, 32)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e63946;
                color: white;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #c1121f; }
        """)
        logout_btn.clicked.connect(self.logout)

        nav_layout.addWidget(shop_title)
        nav_layout.addStretch()
        nav_layout.addWidget(date_label)
        nav_layout.addSpacing(20)
        nav_layout.addWidget(change_pass_btn)
        nav_layout.addSpacing(10)
        nav_layout.addWidget(logout_btn)

        # Content area
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(20)

        # Stats cards
        cards_layout = QGridLayout()
        cards_layout.setSpacing(15)

        self.total_stock_card = self.make_card("Total Stock Items", "0", "#4cc9f0")
        self.today_sales_card = self.make_card("Today's Sales", "Rs. 0", "#f5a623")
        self.low_stock_card   = self.make_card("Low Stock Alert", "0 items", "#e63946")
        self.total_sales_card = self.make_card("Total Sales (All Time)", "Rs. 0", "#06d6a0")

        cards_layout.addWidget(self.total_stock_card, 0, 0)
        cards_layout.addWidget(self.today_sales_card, 0, 1)
        cards_layout.addWidget(self.low_stock_card,   0, 2)
        cards_layout.addWidget(self.total_sales_card, 0, 3)

        # Navigation buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        stock_btn  = self.make_nav_btn("📦  Manage Stock", "#4cc9f0")
        sales_btn  = self.make_nav_btn("🛒  New Sale",     "#06d6a0")
        report_btn = self.make_nav_btn("📊  View Reports", "#f5a623")

        stock_btn.clicked.connect(self.open_stock)
        sales_btn.clicked.connect(self.open_sales)
        report_btn.clicked.connect(self.open_reports)

        btn_layout.addWidget(stock_btn)
        btn_layout.addWidget(sales_btn)
        btn_layout.addWidget(report_btn)

        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh Stats")
        refresh_btn.setFixedHeight(38)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #2e2e3e;
                color: #aaaaaa;
                border-radius: 8px;
                font-size: 12px;
                border: 1px solid #444;
            }
            QPushButton:hover {
                background-color: #3e3e5e;
                color: white;
            }
        """)
        refresh_btn.clicked.connect(self.load_stats)

        content_layout.addLayout(cards_layout)
        content_layout.addSpacing(10)
        content_layout.addLayout(btn_layout)
        content_layout.addSpacing(5)
        content_layout.addWidget(refresh_btn)
        content_layout.addStretch()

        main_layout.addWidget(navbar)
        main_layout.addWidget(content)

        self.load_stats()

    def make_card(self, title, value, color):
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: #2e2e3e;
                border-radius: 10px;
                border-left: 5px solid {color};
            }}
        """)
        frame.setFixedHeight(100)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 10, 15, 10)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #aaaaaa; font-size: 12px;")

        value_lbl = QLabel(value)
        value_lbl.setFont(QFont("Arial", 18, QFont.Bold))
        value_lbl.setStyleSheet(f"color: {color};")
        value_lbl.setObjectName("value")

        layout.addWidget(title_lbl)
        layout.addWidget(value_lbl)
        return frame

    def make_nav_btn(self, text, color):
        btn = QPushButton(text)
        btn.setFixedHeight(55)
        btn.setFont(QFont("Arial", 13, QFont.Bold))
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: #1e1e2e;
                border-radius: 8px;
            }}
            QPushButton:hover {{ opacity: 0.85; }}
        """)
        return btn

    def load_stats(self):
        conn = database.get_connection()
        cursor = conn.cursor()
        today = QDate.currentDate().toString("yyyy-MM-dd")

        cursor.execute("SELECT COUNT(*) FROM stock")
        total_stock = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(total_amount) FROM sales WHERE sale_date LIKE ?",
                       (f"{today}%",))
        today_sales = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(*) FROM stock WHERE quantity < 5")
        low_stock = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(total_amount) FROM sales")
        total_sales = cursor.fetchone()[0] or 0

        conn.close()

        self.total_stock_card.findChild(QLabel, "value").setText(str(total_stock))
        self.today_sales_card.findChild(QLabel, "value").setText(f"Rs. {today_sales:,.0f}")
        self.low_stock_card.findChild(QLabel,   "value").setText(f"{low_stock} items")
        self.total_sales_card.findChild(QLabel, "value").setText(f"Rs. {total_sales:,.0f}")

    def open_stock(self):
        from ui.stock import StockWindow
        self.stock_win = StockWindow()
        self.stock_win.show()

    def open_sales(self):
        from ui.sales import SalesWindow
        self.sales_win = SalesWindow()
        self.sales_win.show()

    def open_reports(self):
        from reports.report_gen import ReportWindow
        self.report_win = ReportWindow()
        self.report_win.show()

    def logout(self):
        from ui.login import LoginWindow
        self.login = LoginWindow()
        self.login.show()
        self.close()

    def change_password(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Change Password")
        dialog.setFixedSize(350, 250)
        dialog.setStyleSheet("background-color: #1e1e2e; color: white;")

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(12)

        title = QLabel("Change Admin Password")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        title.setStyleSheet("color: #4cc9f0;")
        layout.addWidget(title)

        input_style = """
            QLineEdit {
                background-color: #2e2e3e;
                color: white;
                border: 1px solid #444;
                border-radius: 5px;
                padding: 6px;
                font-size: 12px;
            }
            QLineEdit:focus { border: 1px solid #4cc9f0; }
        """

        form = QFormLayout()
        form.setSpacing(10)

        current_pass = QLineEdit()
        current_pass.setEchoMode(QLineEdit.Password)
        current_pass.setStyleSheet(input_style)

        new_pass = QLineEdit()
        new_pass.setEchoMode(QLineEdit.Password)
        new_pass.setStyleSheet(input_style)

        confirm_pass = QLineEdit()
        confirm_pass.setEchoMode(QLineEdit.Password)
        confirm_pass.setStyleSheet(input_style)

        form.addRow("Current Password:", current_pass)
        form.addRow("New Password:", new_pass)
        form.addRow("Confirm Password:", confirm_pass)

        for i in range(form.rowCount()):
            label = form.itemAt(i, QFormLayout.LabelRole)
            if label:
                label.widget().setStyleSheet("color: #aaaaaa; font-size: 12px;")

        layout.addLayout(form)

        btn_layout = QHBoxLayout()

        save_btn = QPushButton("Save")
        save_btn.setFixedHeight(36)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4cc9f0;
                color: #1e1e2e;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #3ab8df; }
        """)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(36)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: white;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #555; }
        """)
        cancel_btn.clicked.connect(dialog.reject)

        def save_password():
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT password FROM admin WHERE id=1")
            actual = cursor.fetchone()[0]
            conn.close()

            if current_pass.text() != actual:
                QMessageBox.warning(dialog, "Error", "Current password is incorrect!")
                return
            if new_pass.text() != confirm_pass.text():
                QMessageBox.warning(dialog, "Error", "New passwords do not match!")
                return
            if len(new_pass.text()) < 4:
                QMessageBox.warning(dialog, "Error", "Password must be at least 4 characters!")
                return

            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE admin SET password=? WHERE id=1", (new_pass.text(),))
            conn.commit()
            conn.close()
            QMessageBox.information(dialog, "Success", "Password changed successfully!")
            dialog.accept()

        save_btn.clicked.connect(save_password)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        dialog.exec_()