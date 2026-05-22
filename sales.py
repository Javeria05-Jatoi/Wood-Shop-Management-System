import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QMainWindow, QWidget, QLabel, QPushButton,
                              QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox,
                              QTableWidget, QTableWidgetItem, QMessageBox,
                              QHeaderView, QDoubleSpinBox, QFrame, QDialog)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from datetime import datetime
import database

class SalesWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("New Sale")
        self.setMinimumSize(950, 650)
        self.setStyleSheet("background-color: #1e1e2e;")
        self.cart = []
        self.stock_data = []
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

        title = QLabel("🛒 New Sale")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #06d6a0;")

        header.addWidget(back_btn)
        header.addSpacing(10)
        header.addWidget(title)
        header.addStretch()

        # Top form
        form_frame = QFrame()
        form_frame.setStyleSheet("QFrame { background-color: #2e2e3e; border-radius: 10px; }")
        form_layout = QHBoxLayout(form_frame)
        form_layout.setContentsMargins(15, 15, 15, 15)
        form_layout.setSpacing(10)

        input_style = """
            QLineEdit, QComboBox, QDoubleSpinBox {
                background-color: #1e1e2e;
                color: white;
                border: 1px solid #444;
                border-radius: 5px;
                padding: 6px;
                font-size: 12px;
                min-height: 30px;
            }
            QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {
                border: 1px solid #06d6a0;
            }
        """

        item_label = QLabel("Select Item:")
        item_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")

        self.item_combo = QComboBox()
        self.item_combo.setStyleSheet(input_style)
        self.item_combo.setMinimumWidth(200)
        self.item_combo.currentIndexChanged.connect(self.on_item_selected)

        qty_label = QLabel("Quantity:")
        qty_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")

        self.qty_input = QDoubleSpinBox()
        self.qty_input.setRange(0.01, 99999)
        self.qty_input.setDecimals(2)
        self.qty_input.setValue(1)
        self.qty_input.setStyleSheet(input_style)
        self.qty_input.setFixedWidth(100)

        self.unit_label = QLabel("Unit: —")
        self.unit_label.setStyleSheet("color: #4cc9f0; font-size: 12px; min-width: 80px;")

        price_label = QLabel("Sale Price:")
        price_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")

        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 9999999)
        self.price_input.setDecimals(2)
        self.price_input.setPrefix("Rs. ")
        self.price_input.setStyleSheet(input_style)
        self.price_input.setFixedWidth(140)

        add_btn = QPushButton("+ Add to Cart")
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
        add_btn.clicked.connect(self.add_to_cart)

        form_layout.addWidget(item_label)
        form_layout.addWidget(self.item_combo)
        form_layout.addWidget(qty_label)
        form_layout.addWidget(self.qty_input)
        form_layout.addWidget(self.unit_label)
        form_layout.addWidget(price_label)
        form_layout.addWidget(self.price_input)
        form_layout.addWidget(add_btn)

        # Customer name
        cust_layout = QHBoxLayout()
        cust_label = QLabel("Customer Name (Optional):")
        cust_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")
        self.customer_input = QLineEdit()
        self.customer_input.setPlaceholderText("Enter customer name...")
        self.customer_input.setFixedHeight(34)
        self.customer_input.setStyleSheet("""
            QLineEdit {
                background-color: #2e2e3e;
                color: white;
                border: 1px solid #444;
                border-radius: 5px;
                padding: 0 10px;
                font-size: 12px;
            }
            QLineEdit:focus { border: 1px solid #06d6a0; }
        """)
        cust_layout.addWidget(cust_label)
        cust_layout.addWidget(self.customer_input)
        cust_layout.addStretch()

        # Cart table
        cart_title = QLabel("Cart Items")
        cart_title.setFont(QFont("Arial", 12, QFont.Bold))
        cart_title.setStyleSheet("color: #f5a623;")

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(6)
        self.cart_table.setHorizontalHeaderLabels([
            "Item Name", "Quantity", "Unit", "Sale Price", "Total", "Remove"
        ])
        self.cart_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.cart_table.setStyleSheet("""
            QTableWidget {
                background-color: #2e2e3e;
                color: white;
                border: none;
                gridline-color: #444;
                font-size: 12px;
            }
            QHeaderView::section {
                background-color: #12121f;
                color: #06d6a0;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
            QTableWidget::item:selected { background-color: #3e3e5e; }
        """)
        self.cart_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.cart_table.verticalHeader().setVisible(False)

        # Bottom total and confirm
        bottom_layout = QHBoxLayout()

        self.total_label = QLabel("Total: Rs. 0.00")
        self.total_label.setFont(QFont("Arial", 15, QFont.Bold))
        self.total_label.setStyleSheet("color: #f5a623;")

        confirm_btn = QPushButton("✔ Confirm Sale")
        confirm_btn.setFixedHeight(42)
        confirm_btn.setStyleSheet("""
            QPushButton {
                background-color: #f5a623;
                color: #1e1e2e;
                border-radius: 7px;
                font-weight: bold;
                font-size: 14px;
                padding: 0 25px;
            }
            QPushButton:hover { background-color: #e6951a; }
        """)
        confirm_btn.clicked.connect(self.confirm_sale)

        clear_btn = QPushButton("Clear Cart")
        clear_btn.setFixedHeight(42)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #e63946;
                color: white;
                border-radius: 7px;
                font-size: 13px;
                padding: 0 20px;
            }
            QPushButton:hover { background-color: #c1121f; }
        """)
        clear_btn.clicked.connect(self.clear_cart)

        bottom_layout.addWidget(self.total_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(clear_btn)
        bottom_layout.addWidget(confirm_btn)

        layout.addLayout(header)
        layout.addWidget(form_frame)
        layout.addLayout(cust_layout)
        layout.addWidget(cart_title)
        layout.addWidget(self.cart_table)
        layout.addLayout(bottom_layout)

        self.load_items()

    def load_items(self):
        self.item_combo.clear()
        self.stock_data = []
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, unit, sale_price, quantity FROM stock")
        rows = cursor.fetchall()
        conn.close()
        for row in rows:
            self.item_combo.addItem(row[1])
            self.stock_data.append(row)
        if self.stock_data:
            self.on_item_selected()

    def on_item_selected(self):
        idx = self.item_combo.currentIndex()
        if idx >= 0 and self.stock_data:
            item = self.stock_data[idx]
            self.unit_label.setText(f"Unit: {item[2]}")
            self.price_input.setValue(item[3] or 0)

    def add_to_cart(self):
        idx = self.item_combo.currentIndex()
        if idx < 0 or not self.stock_data:
            QMessageBox.warning(self, "Error", "Please select an item!")
            return

        item = self.stock_data[idx]
        qty = self.qty_input.value()
        price = self.price_input.value()

        if qty <= 0:
            QMessageBox.warning(self, "Error", "Quantity must be greater than 0!")
            return

        if qty > item[4]:
            QMessageBox.warning(self, "Stock Error",
                                f"Only {item[4]} {item[2]} available in stock!")
            return

        total = qty * price
        cart_item = {
            "stock_id": item[0],
            "name": item[1],
            "quantity": qty,
            "unit": item[2],
            "price": price,
            "total": total
        }
        self.cart.append(cart_item)
        self.refresh_cart()

    def refresh_cart(self):
        self.cart_table.setRowCount(len(self.cart))
        grand_total = 0

        for row_idx, item in enumerate(self.cart):
            self.cart_table.setItem(row_idx, 0, QTableWidgetItem(item["name"]))
            self.cart_table.setItem(row_idx, 1, QTableWidgetItem(str(item["quantity"])))
            self.cart_table.setItem(row_idx, 2, QTableWidgetItem(item["unit"]))
            self.cart_table.setItem(row_idx, 3, QTableWidgetItem(f"Rs. {item['price']:,.2f}"))
            self.cart_table.setItem(row_idx, 4, QTableWidgetItem(f"Rs. {item['total']:,.2f}"))

            for col in range(5):
                if self.cart_table.item(row_idx, col):
                    self.cart_table.item(row_idx, col).setTextAlignment(Qt.AlignCenter)

            remove_btn = QPushButton("Remove")
            remove_btn.setFixedHeight(26)
            remove_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e63946;
                    color: white;
                    border-radius: 4px;
                    font-size: 11px;
                    font-weight: bold;
                }
            """)
            remove_btn.clicked.connect(lambda _, i=row_idx: self.remove_from_cart(i))
            self.cart_table.setCellWidget(row_idx, 5, remove_btn)
            grand_total += item["total"]

        self.total_label.setText(f"Total: Rs. {grand_total:,.2f}")

    def remove_from_cart(self, index):
        self.cart.pop(index)
        self.refresh_cart()

    def clear_cart(self):
        self.cart = []
        self.refresh_cart()

    def confirm_sale(self):
        if not self.cart:
            QMessageBox.warning(self, "Error", "Cart is empty!")
            return

        customer = self.customer_input.text().strip() or "Walk-in Customer"
        sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = database.get_connection()
        cursor = conn.cursor()

        for item in self.cart:
            cursor.execute("""
                INSERT INTO sales (stock_id, item_name, quantity_sold, unit,
                                   sale_price, total_amount, customer_name, sale_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (item["stock_id"], item["name"], item["quantity"], item["unit"],
                  item["price"], item["total"], customer, sale_date))

            cursor.execute("UPDATE stock SET quantity = quantity - ? WHERE id = ?",
                           (item["quantity"], item["stock_id"]))

        conn.commit()
        conn.close()

        grand_total = sum(i["total"] for i in self.cart)
        self.show_receipt(customer, sale_date, self.cart.copy(), grand_total)

        self.cart = []
        self.refresh_cart()
        self.customer_input.clear()
        self.load_items()

    def show_receipt(self, customer, sale_date, items, grand_total):
        from PyQt5.QtWidgets import (QVBoxLayout, QHBoxLayout,
                                      QLabel, QPushButton, QFrame)
        from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
        from PyQt5.QtGui import QTextDocument

        dialog = QDialog(self)
        dialog.setWindowTitle("Sale Receipt")
        dialog.setFixedSize(420, 580)
        dialog.setStyleSheet("background-color: #1e1e2e;")

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        # Receipt white frame
        receipt_frame = QFrame()
        receipt_frame.setStyleSheet("QFrame { background-color: white; border-radius: 8px; }")
        receipt_layout = QVBoxLayout(receipt_frame)
        receipt_layout.setContentsMargins(20, 20, 20, 20)
        receipt_layout.setSpacing(5)

        def make_label(text, size=11, bold=False, color="black", align=Qt.AlignLeft):
            lbl = QLabel(text)
            weight = QFont.Bold if bold else QFont.Normal
            lbl.setFont(QFont("Arial", size, weight))
            lbl.setStyleSheet(f"color: {color}; background: transparent;")
            lbl.setAlignment(align)
            return lbl

        # Shop header
        receipt_layout.addWidget(
            make_label("WOOD SHOP MANAGER", 14, True, "#8B4513", Qt.AlignCenter))
        receipt_layout.addWidget(
            make_label("Sales Receipt", 10, False, "#666666", Qt.AlignCenter))

        line1 = QFrame()
        line1.setFrameShape(QFrame.HLine)
        line1.setStyleSheet("color: #cccccc;")
        receipt_layout.addWidget(line1)

        receipt_layout.addWidget(make_label(f"Date: {sale_date}", 9, False, "#333333"))
        receipt_layout.addWidget(make_label(f"Customer: {customer}", 9, False, "#333333"))

        line2 = QFrame()
        line2.setFrameShape(QFrame.HLine)
        line2.setStyleSheet("color: #cccccc;")
        receipt_layout.addWidget(line2)

        # Items header
        header_row = QHBoxLayout()
        header_row.addWidget(make_label("Item", 9, True, "#333333"))
        header_row.addWidget(make_label("Qty", 9, True, "#333333", Qt.AlignCenter))
        header_row.addWidget(make_label("Price", 9, True, "#333333", Qt.AlignCenter))
        header_row.addWidget(make_label("Total", 9, True, "#333333", Qt.AlignRight))
        receipt_layout.addLayout(header_row)

        line3 = QFrame()
        line3.setFrameShape(QFrame.HLine)
        line3.setStyleSheet("color: #cccccc;")
        receipt_layout.addWidget(line3)

        # Items list
        for item in items:
            item_row = QHBoxLayout()
            item_row.addWidget(make_label(item["name"], 9, False, "#333333"))
            item_row.addWidget(make_label(
                f"{item['quantity']} {item['unit']}", 9, False, "#333333", Qt.AlignCenter))
            item_row.addWidget(make_label(
                f"Rs.{item['price']:,.0f}", 9, False, "#333333", Qt.AlignCenter))
            item_row.addWidget(make_label(
                f"Rs.{item['total']:,.0f}", 9, False, "#333333", Qt.AlignRight))
            receipt_layout.addLayout(item_row)

        line4 = QFrame()
        line4.setFrameShape(QFrame.HLine)
        line4.setStyleSheet("color: #cccccc;")
        receipt_layout.addWidget(line4)

        # Grand total
        total_row = QHBoxLayout()
        total_row.addWidget(make_label("GRAND TOTAL:", 12, True, "#333333"))
        total_row.addWidget(make_label(
            f"Rs. {grand_total:,.2f}", 12, True, "#8B4513", Qt.AlignRight))
        receipt_layout.addLayout(total_row)

        line5 = QFrame()
        line5.setFrameShape(QFrame.HLine)
        line5.setStyleSheet("color: #cccccc;")
        receipt_layout.addWidget(line5)

        receipt_layout.addWidget(
            make_label("Thank you for your business!", 9, False, "#666666", Qt.AlignCenter))

        layout.addWidget(receipt_frame)

        # Print and Close buttons
        btn_layout = QHBoxLayout()

        print_btn = QPushButton("🖨️ Print Receipt")
        print_btn.setFixedHeight(40)
        print_btn.setStyleSheet("""
            QPushButton {
                background-color: #06d6a0;
                color: #1e1e2e;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #04b885; }
        """)

        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(40)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: white;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #555; }
        """)
        close_btn.clicked.connect(dialog.accept)

        def print_receipt():
            printer = QPrinter(QPrinter.HighResolution)
            print_dialog = QPrintDialog(printer, dialog)
            if print_dialog.exec_() == QPrintDialog.Accepted:
                html = f"""
                <html><body style='font-family: Arial; padding: 20px;'>
                <h2 style='text-align:center; color:#8B4513;'>WOOD SHOP MANAGER</h2>
                <p style='text-align:center; color:#666;'>Sales Receipt</p>
                <hr>
                <p><b>Date:</b> {sale_date}</p>
                <p><b>Customer:</b> {customer}</p>
                <hr>
                <table width='100%' border='0'>
                <tr>
                    <th align='left'>Item</th>
                    <th align='center'>Qty</th>
                    <th align='center'>Price</th>
                    <th align='right'>Total</th>
                </tr>
                <tr><td colspan='4'><hr></td></tr>
                """
                for item in items:
                    html += f"""
                <tr>
                    <td>{item['name']}</td>
                    <td align='center'>{item['quantity']} {item['unit']}</td>
                    <td align='center'>Rs.{item['price']:,.0f}</td>
                    <td align='right'>Rs.{item['total']:,.0f}</td>
                </tr>"""
                html += f"""
                <tr><td colspan='4'><hr></td></tr>
                <tr>
                    <td colspan='3'><b>GRAND TOTAL:</b></td>
                    <td align='right'><b>Rs. {grand_total:,.2f}</b></td>
                </tr>
                </table>
                <hr>
                <p style='text-align:center; color:#666;'>Thank you for your business!</p>
                </body></html>
                """
                doc = QTextDocument()
                doc.setHtml(html)
                doc.print_(printer)

        print_btn.clicked.connect(print_receipt)
        btn_layout.addWidget(print_btn)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        dialog.exec_()