import sys
import json
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTableWidget, QTableWidgetItem, 
                             QLineEdit, QPushButton, QLabel, QTabWidget, 
                             QComboBox, QMessageBox, QHeaderView, QDialog, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

# --- ФАЙЛЫ ---
ORDERS_FILE = "autoservice_orders.json"
CLIENTS_FILE = "clients_db.json"
SERVICES_FILE = "services_db.json"

USERS = {
    "admin": {"password": "123", "role": "admin"},
    "master": {"password": "456", "role": "master"},
    "boss": {"password": "789", "role": "director"}
}

# --- СТИЛИ ---
STYLE_SHEET = """
QMainWindow, QDialog { background-color: #1e1e1e; }
QTabWidget::pane { border: 1px solid #333; background: #252525; }
QTabBar::tab { background: #333; color: #aaa; padding: 12px 25px; }
QTabBar::tab:selected { background: #252525; color: #00aaff; border-bottom: 2px solid #00aaff; }
QWidget { color: #d4d4d4; font-family: 'Segoe UI'; font-size: 13px; }
QLineEdit, QComboBox { 
    background-color: #333333; border: 1px solid #444; 
    padding: 8px; border-radius: 4px; color: #fff; 
}
QPushButton { 
    background-color: #007acc; border: none; padding: 10px; 
    border-radius: 4px; color: white; font-weight: bold;
}
QPushButton:hover { background-color: #0098ff; }
QTableWidget { 
    background-color: #252525; gridline-color: #333; 
    alternate-background-color: #2d2d2d; 
}
QHeaderView::section { background-color: #333; color: #00aaff; padding: 5px; border: 1px solid #111; }
"""

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Авторизация")
        self.setFixedSize(350, 250)
        self.setStyleSheet(STYLE_SHEET)
        self.user_data = None
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 30, 40, 30)
        title = QLabel("ВХОД В СИСТЕМУ")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #00aaff; margin-bottom: 10px;")
        self.login_input = QLineEdit(placeholderText="Логин")
        self.pass_input = QLineEdit(placeholderText="Пароль")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        btn_login = QPushButton("ВОЙТИ")
        btn_login.clicked.connect(self.check_auth)
        layout.addWidget(title); layout.addWidget(self.login_input); layout.addWidget(self.pass_input); layout.addWidget(btn_login)
        self.setLayout(layout)

    def check_auth(self):
        login = self.login_input.text().lower()
        if login in USERS and USERS[login]["password"] == self.pass_input.text():
            self.user_data = USERS[login]; self.accept()
        else: QMessageBox.critical(self, "Ошибка", "Неверный логин или пароль!")

class AutoServiceApp(QMainWindow):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info
        self.setWindowTitle(f"ИС Автосервис — [{user_info['role'].upper()}]")
        self.resize(1100, 750)
        self.load_data()
        self.init_ui()
        self.refresh_ui()

    def load_data(self):
        def read(f, d):
            if not os.path.exists(f): return d
            try:
                with open(f, "r", encoding="utf-8") as file: return json.load(file)
            except: return d
        self.orders = read(ORDERS_FILE, [])
        self.clients = read(CLIENTS_FILE, {})
        self.services = read(SERVICES_FILE, {"Диагностика": 1500, "Замена масла": 3000})

    def save_data(self):
        for f, d in [(ORDERS_FILE, self.orders), (CLIENTS_FILE, self.clients), (SERVICES_FILE, self.services)]:
            with open(f, "w", encoding="utf-8") as file: json.dump(d, file, ensure_ascii=False, indent=4)

    def init_ui(self):
        self.setStyleSheet(STYLE_SHEET)
        self.tabs = QTabWidget(); self.setCentralWidget(self.tabs)
        
        # --- ВКЛАДКА АДМИНА ---
        self.tab_admin = QWidget(); l1 = QVBoxLayout(self.tab_admin)
        f = QFrame(); f.setStyleSheet("background: #2d2d2d; border-radius: 5px;"); fl = QVBoxLayout(f)
        self.cb_c = QComboBox(); self.cb_c.setEditable(True); self.cb_c.currentTextChanged.connect(self.lookup)
        self.in_n = QLineEdit(placeholderText="ФИО клиента")
        self.in_a = QLineEdit(placeholderText="Автомобиль"); self.in_p = QLineEdit(placeholderText="Госномер")
        self.cb_s = QComboBox()
        btn_add = QPushButton("ОФОРМИТЬ ЗАКАЗ"); btn_add.clicked.connect(self.add_order)
        r1 = QHBoxLayout(); r1.addWidget(QLabel("Клиент:")); r1.addWidget(self.cb_c, 2); r1.addWidget(self.in_n, 2)
        r2 = QHBoxLayout(); r2.addWidget(self.in_a); r2.addWidget(self.in_p); r2.addWidget(self.cb_s)
        fl.addLayout(r1); fl.addLayout(r2); fl.addWidget(btn_add)
        self.table_a = QTableWidget(); self.table_a.setColumnCount(7)
        self.table_a.setHorizontalHeaderLabels(["ID", "ФИО", "Авто", "Номер", "Услуга", "Цена", "Статус"])
        self.table_a.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        l1.addWidget(f); l1.addWidget(self.table_a)
        
        # --- ВКЛАДКА МАСТЕРА ---
        self.tab_master = QWidget(); l2 = QVBoxLayout(self.tab_master)
        self.table_m = QTableWidget(); self.table_m.setColumnCount(5)
        self.table_m.setHorizontalHeaderLabels(["ID", "Авто", "Номер", "Задача", "Статус"])
        self.table_m.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        hb = QHBoxLayout(); b_w = QPushButton("В РАБОТУ"); b_d = QPushButton("ГОТОВО")
        b_w.clicked.connect(lambda: self.set_status("В работе")); b_d.clicked.connect(lambda: self.set_status("Выполнено"))
        hb.addWidget(b_w); hb.addWidget(b_d)
        l2.addWidget(QLabel("<b>ТЕКУЩИЕ ЗАКАЗЫ В ЦЕХУ:</b>")); l2.addWidget(self.table_m); l2.addLayout(hb)

        # --- ВКЛАДКА ДИРЕКТОРА ---
        self.tab_director = QWidget(); l3 = QVBoxLayout(self.tab_director)
        self.lbl_rev = QLabel("Выручка: 0 руб."); self.lbl_rev.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_rev.setStyleSheet("font-size: 20px; border: 1px solid #00aaff; padding: 50px; background: #2d2d2d; border-radius: 10px;")
        btn_reset = QPushButton("СБРОСИТЬ ВЫРУЧКУ (ЗАКРЫТЬ СМЕНУ)"); btn_reset.setStyleSheet("background: #b71c1c;")
        btn_reset.clicked.connect(self.reset_revenue)
        l3.addStretch(); l3.addWidget(self.lbl_rev); l3.addWidget(btn_reset); l3.addStretch()

        # --- НОВАЯ ВКЛАДКА УСЛУГ ---
        self.tab_services = QWidget(); l4 = QVBoxLayout(self.tab_services)
        l4.addWidget(QLabel("<b>ДОБАВЛЕНИЕ НОВОЙ УСЛУГИ:</b>"))
        hs = QHBoxLayout()
        self.in_new_service = QLineEdit(placeholderText="Название услуги")
        self.in_new_price = QLineEdit(placeholderText="Цена (руб)")
        btn_save_s = QPushButton("СОХРАНИТЬ УСЛУГУ"); btn_save_s.clicked.connect(self.add_new_service)
        hs.addWidget(self.in_new_service, 2); hs.addWidget(self.in_new_price, 1); hs.addWidget(btn_save_s, 1)
        self.table_s = QTableWidget(); self.table_s.setColumnCount(2)
        self.table_s.setHorizontalHeaderLabels(["Услуга", "Цена (руб)"])
        self.table_s.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        l4.addLayout(hs); l4.addWidget(self.table_s)

        self.tabs.addTab(self.tab_admin, "Администратор")
        self.tabs.addTab(self.tab_master, "Мастер")
        self.tabs.addTab(self.tab_director, "Директор")
        self.tabs.addTab(self.tab_services, "Услуги")
        
        # Права
        role = self.user_info['role']
        if role == "master":
            for i in [0, 2, 3]: self.tabs.setTabEnabled(i, False)
            self.tabs.setCurrentIndex(1)
        elif role == "admin":
            self.tabs.setTabEnabled(2, False)

    def lookup(self, t):
        if t in self.clients:
            c = self.clients[t]; self.in_n.setText(c['name']); self.in_a.setText(c['car']); self.in_p.setText(c['plate'])

    def add_order(self):
        ph = self.cb_c.currentText()
        if not ph or not self.in_n.text() or not self.cb_s.currentData(): return
        self.clients[ph] = {"name": self.in_n.text(), "car": self.in_a.text(), "plate": self.in_p.text()}
        s_data = self.cb_s.currentData()
        new_id = max([o['id'] for o in self.orders], default=0) + 1
        self.orders.append({"id": new_id, "phone": ph, "name": self.in_n.text(), "car": self.in_a.text(), 
                            "plate": self.in_p.text(), "service": s_data, "price": self.services[s_data], "status": "Новый"})
        self.save_data(); self.refresh_ui()

    def add_new_service(self):
        name = self.in_new_service.text().strip()
        price = self.in_new_price.text().strip()
        if name and price.isdigit():
            self.services[name] = int(price)
            self.in_new_service.clear(); self.in_new_price.clear()
            self.save_data(); self.refresh_ui()
            QMessageBox.information(self, "Успех", f"Услуга '{name}' добавлена!")

    def set_status(self, s):
        row = self.table_m.currentRow()
        if row < 0: return
        oid = int(self.table_m.item(row, 0).text())
        for o in self.orders:
            if o['id'] == oid: o['status'] = s
        self.save_data(); self.refresh_ui()

    def reset_revenue(self):
        if QMessageBox.question(self, "Сброс", "Сбросить выручку?") == QMessageBox.StandardButton.Yes:
            for o in self.orders:
                if o['status'] == "Выполнено": o['status'] = "Архив"
            self.save_data(); self.refresh_ui()

    def refresh_ui(self):
        self.cb_c.clear(); self.cb_c.addItems(sorted(self.clients.keys()))
        self.cb_s.clear()
        self.table_s.setRowCount(len(self.services))
        for i, (k, v) in enumerate(self.services.items()):
            self.cb_s.addItem(f"{k} ({v}р.)", k)
            self.table_s.setItem(i, 0, QTableWidgetItem(k))
            self.table_s.setItem(i, 1, QTableWidgetItem(str(v)))

        self.table_a.setRowCount(len(self.orders))
        for i, o in enumerate(self.orders):
            self.table_a.setItem(i, 0, QTableWidgetItem(str(o['id']))); self.table_a.setItem(i, 1, QTableWidgetItem(o['name']))
            self.table_a.setItem(i, 2, QTableWidgetItem(o['car'])); self.table_a.setItem(i, 3, QTableWidgetItem(o['plate']))
            self.table_a.setItem(i, 4, QTableWidgetItem(o['service'])); self.table_a.setItem(i, 5, QTableWidgetItem(str(o['price'])))
            it = QTableWidgetItem(o['status'])
            if o['status'] == "Новый": it.setForeground(QColor("#00aaff"))
            elif o['status'] == "В работе": it.setForeground(QColor("#ffeb3b"))
            elif o['status'] == "Выполнено": it.setForeground(QColor("#4caf50"))
            self.table_a.setItem(i, 6, it)

        m_list = [o for o in self.orders if o['status'] not in ["Выполнено", "Архив"]]
        self.table_m.setRowCount(len(m_list))
        for i, o in enumerate(m_list):
            self.table_m.setItem(i, 0, QTableWidgetItem(str(o['id']))); self.table_m.setItem(i, 1, QTableWidgetItem(o['car']))
            self.table_m.setItem(i, 2, QTableWidgetItem(o['plate'])); self.table_m.setItem(i, 3, QTableWidgetItem(o['service']))
            self.table_m.setItem(i, 4, QTableWidgetItem(o['status']))

        rev = sum(o['price'] for o in self.orders if o['status'] == "Выполнено")
        self.lbl_rev.setText(f"ОТЧЕТ РУКОВОДИТЕЛЯ\n\nВыручка за смену: {rev} руб.\nВсего клиентов: {len(self.clients)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    log = LoginDialog()
    if log.exec() == QDialog.DialogCode.Accepted:
        w = AutoServiceApp(log.user_data); w.show(); sys.exit(app.exec())
