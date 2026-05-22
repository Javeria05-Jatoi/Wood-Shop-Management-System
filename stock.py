import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QMainWindow, QWidget, QLabel, QPushButton,
                              QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox,
                              QTableWidget, QTableWidgetItem, QMessageBox,
                              QHeaderView, QFormLayout, QDialog, QDoubleSpinBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from datetime import datetime
import database

class AddItemDialog(QDialog):
    def __init__(self, parent=None, item_data=None):
        super().__init__(parent)
        self.item_data = item_data
        self.setWindowTitle("Add New Item" if not item_data else "Edit Item")
        self.setFixedSize(400, 420)
        self.setStyleSheet("background-color: #1e1e2e; color: white;")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(25, 25, 25, 25)

        title = QLabel("Add New Stock Item" if not self.item_data else "Edit Stock Item")
        title.setFont(QFont("Arial", 13, QFont.Bold))
        title.setStyleSheet("color: #f5a623;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        input_style = """
            QLineEdit, QComboBox, QDoubleSpinBox {
                background-color: #2e2e3e;
                color: white;
                border: 1px solid #444;
                border-radius: 5px;
                padding: 6px;
                font-size: 12px;
            }
            QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {
                border: 1px solid #f5a623;
            }
        """

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Sheesham Door")
        self.name_input.setStyleSheet(input_style)

        self.category_input = QComboBox()
        self.category_input.addItems(["Door", "Window Frame", "Dari",
                                       "Chokhat", "Plywood", "Other"])
        self.category_input.setStyleSheet(input_style)

        self.qty_input = QDoubleSpinBox()
        self.qty_input.setRange(0, 99999)
        self.qty_input.setDecimals(2)
        self.qty_input.setStyleSheet(input_style)

        self.unit_input = QComboBox()
        self.unit_input.addItems(["Piece", "Square Feet", "Meter",
                                   "Running Feet", "Dozen", "Kg"])
        self.unit_input.setStyleSheet(input_style)

        self.purchase_price_input = QDoubleSpinBox()
        self.purchase_price_input.setRange(0, 9999999)
        self.purchase_price_input.setDecimals(2)
        self.purchase_price_input.setPrefix("Rs. ")
        self.purchase_price_input.setStyleSheet(input_style)

        self.sale_price_input = QDoubleSpinBox()
        self.sale_price_input.setRange(0, 9999999)
        self.sale_price_input.setDecimals(2)
        self.sale_price_input.setPrefix("Rs. ")
        self.sale_price_input.setStyleSheet(input_style)

        form.addRow("Item Name:", self.name_input)
        form.addRow("Category:", self.category_input)
        form.addRow("Quantity:", self.qty_input)
        form.addRow("Unit:", self.unit_input)
        form.addRow("Purchase Price:", self.purchase_price_input)
        form.addRow("Sale Price:", self.sale_price_input)

        for i in range(form.rowCount()):
            label = form.itemAt(i, QFormLayout.LabelRole)
            if label:
                label.widget().setStyleSheet("color: #aaaaaa; font-size: 12px;")

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save Item")
        save_btn.setFixedHeight(38)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #06d6a0;
                color: #1e1e2e;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #04b885; }
        """)
        save_btn.clicked.connect(self.save_item)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(38)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: white;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #555; }
        """)
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        if self.item_data:
            self.name_input.setText(self.item_data[1])
            idx = self.category_input.findText(self.item_data[2])
            if idx >= 0:
                self.category_input.setCurrentIndex(idx)
            self.qty_input.setValue(self.item_data[3])
            idx2 = self.unit_input.findText(self.item_data[4])
            if idx2 >= 0:
                self.unit_input.setCurrentIndex(idx2)
            self.purchase_price_input.setValue(self.item_data[5] or 0)
            self.sale_price_input.setValue(self.item_data[6] or 0)

    def save_item(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Item name is required!")
            return

        self.result_data = {
            "name": name,
            "category": self.category_input.currentText(),
            "quantity": self.qty_input.value(),
            "unit": self.unit_input.currentText(),
            "purchase_price": self.purchase_price_input.value(),
            "sale_price": self.sale_price_input.value(),
            "added_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.accept()


class StockWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Stock Management")
        self.setMinimumSize(900, 600)
        self.setStyleSheet("background-color: #1e1e2e;")
        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        # Header with Back button
        header = QHBoxLayout()

        back_btn = QPushButton("← Back")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(80)
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: white;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #555; }
        """)
        back_btn.clicked.connect(self.close)

        title = QLabel("📦 Stock Management")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #f5a623;")

        add_btn = QPushButton("+ Add New Item")
        add_btn.setFixedHeight(38)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #06d6a0;
                color: #1e1e2e;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                padding: 0 15px;
            }
            QPushButton:hover { background-color: #04b885; }
        """)
        add_btn.clicked.connect(self.add_item)

        header.addWidget(back_btn)
        header.addSpacing(10)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(add_btn)

        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search items...")
        self.search_input.setFixedHeight(36)
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: #2e2e3e;
                color: white;
                border: 1px solid #444;
                border-radius: 6px;
                padding: 0 10px;
                font-size: 13px;
            }
            QLineEdit:focus { border: 1px solid #f5a623; }
        """)
        self.search_input.textChanged.connect(self.load_stock)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Item Name", "Category", "Quantity",
            "Unit", "Purchase Price", "Sale Price", "Actions"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #2e2e3e;
                color: white;
                border: none;
                gridline-color: #444;
                font-size: 12px;
            }
            QHeaderView::section {
                background-color: #12121f;
                color: #f5a623;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QTableWidget::item:selected { background-color: #3e3e5e; }
        """)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)

        layout.addLayout(header)
        layout.addWidget(self.search_input)
        layout.addWidget(self.table)

        self.load_stock()

    def load_stock(self):
        search = self.search_input.text().strip()
        conn = database.get_connection()
        cursor = conn.cursor()

        if search:
            cursor.execute("SELECT * FROM stock WHERE name LIKE ? OR category LIKE ?",
                           (f"%{search}%", f"%{search}%"))
        else:
            cursor.execute("SELECT * FROM stock")

        rows = cursor.fetchall()
        conn.close()

        self.table.setRowCount(len(rows))
        for row_idx, row in enumerate(rows):
            for col_idx, value in enumerate(row):
                if col_idx in [5, 6] and value is not None:
                    item = QTableWidgetItem(f"Rs. {value:,.2f}")
                else:
                    item = QTableWidgetItem(str(value) if value else "")
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row_idx, col_idx, item)

            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 2, 4, 2)
            action_layout.setSpacing(5)

            edit_btn = QPushButton("Edit")
            edit_btn.setFixedHeight(26)
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4cc9f0;
                    color: #1e1e2e;
                    border-radius: 4px;
                    font-weight: bold;
                    font-size: 11px;
                }
            """)
            edit_btn.clicked.connect(lambda _, r=row: self.edit_item(r))

            delete_btn = QPushButton("Delete")
            delete_btn.setFixedHeight(26)
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e63946;
                    color: white;
                    border-radius: 4px;
                    font-weight: bold;
                    font-size: 11px;
                }
            """)
            delete_btn.clicked.connect(lambda _, rid=row[0]: self.delete_item(rid))

            action_layout.addWidget(edit_btn)
            action_layout.addWidget(delete_btn)
            self.table.setCellWidget(row_idx, 7, action_widget)

    def add_item(self):
        dialog = AddItemDialog(self)
        if dialog.exec_():
            d = dialog.result_data
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO stock (name, category, quantity, unit,
                                   purchase_price, sale_price, added_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (d["name"], d["category"], d["quantity"], d["unit"],
                  d["purchase_price"], d["sale_price"], d["added_date"]))
            conn.commit()
            conn.close()
            self.load_stock()

    def edit_item(self, item_data):
        dialog = AddItemDialog(self, item_data)
        if dialog.exec_():
            d = dialog.result_data
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE stock SET name=?, category=?, quantity=?, unit=?,
                purchase_price=?, sale_price=? WHERE id=?
            """, (d["name"], d["category"], d["quantity"], d["unit"],
                  d["purchase_price"], d["sale_price"], item_data[0]))
            conn.commit()
            conn.close()
            self.load_stock()

    def delete_item(self, item_id):
        reply = QMessageBox.question(self, "Confirm Delete",
                                     "Are you sure you want to delete this item?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM stock WHERE id=?", (item_id,))
            conn.commit()
            conn.close()
            self.load_stock()