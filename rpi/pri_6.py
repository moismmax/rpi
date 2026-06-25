import sys
import hashlib
import os
import re
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QStackedWidget, QFormLayout, QTextEdit, QMessageBox)
from PyQt6.QtCore import Qt

FILE_NAME = 'data.txt'

class UserManager:
    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def get_users_list():
        """Считывает файл и возвращает список пользователей (каждый - список из 7 строк)"""
        if not os.path.exists(FILE_NAME): return []
        with open(FILE_NAME, 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f.readlines()]
        return [lines[i:i+7] for i in range(0, len(lines), 7)]

    @staticmethod
    def check_exists(login, email, phone):
        """Проверяет уникальность логина, почты и телефона"""
        users = UserManager.get_users_list()
        for u in users:
            if len(u) < 4: continue
            if u[0] == login: return "Логин уже занят"
            if u[2] == email: return "Email уже зарегистрирован"
            if u[3] == phone: return "Телефон уже зарегистрирован"
        return None

class RegistrationWindow(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        layout = QFormLayout()

        # Поля ввода
        self.login_in = QLineEdit()
        self.pass_in = QLineEdit(); self.pass_in.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_in = QLineEdit(); self.confirm_in.setEchoMode(QLineEdit.EchoMode.Password)
        self.email_in = QLineEdit()
        self.phone_in = QLineEdit()
        self.fio_in = QLineEdit()
        self.about_in = QTextEdit(); self.about_in.setMaximumHeight(60)
        
        # Подсказка для ошибок
        self.error_label = QLabel("")
        self.error_label.setWordWrap(True)
        self.error_label.setStyleSheet("color: #d32f2f; font-weight: bold;")

        layout.addRow("Логин (5+ симв.):", self.login_in)
        layout.addRow("Пароль (сложный):", self.pass_in)
        layout.addRow("Повтор пароля:", self.confirm_in)
        layout.addRow("Email:", self.email_in)
        layout.addRow("Телефон (+7/8):", self.phone_in)
        layout.addRow("ФИО (опционально):", self.fio_in)
        layout.addRow("О себе:", self.about_in)
        layout.addRow(self.error_label)

        btn_reg = QPushButton("Зарегистрироваться")
        btn_reg.setFixedHeight(40)
        btn_reg.setStyleSheet("background-color: #2e7d32; color: white;")
        btn_reg.clicked.connect(self.validate_registration)
        
        layout.addRow(btn_reg)
        layout.addRow(QPushButton("Назад", clicked=lambda: controller.setCurrentIndex(0)))
        self.setLayout(layout)

    def is_complex(self, p):
        return (len(p) >= 8 and any(c.islower() for c in p) and 
                any(c.isupper() for c in p) and any(c.isdigit() for c in p) and 
                any(not c.isalnum() for c in p))

    def validate_registration(self):
        # 1. Логин
        login = self.login_in.text().strip()
        if not (login.isalnum() and login.isascii() and len(login) >= 5):
            self.error_label.setText("Логин: от 5 латинских букв и цифр")
            return

        # 2. Пароль
        pwd = self.pass_in.text()
        if not self.is_complex(pwd):
            self.error_label.setText("Пароль: 8+ симв, заглавная, строчная, цифра и спецсимвол")
            return

        if pwd != self.confirm_in.text():
            self.error_label.setText("Пароли не совпадают! Поля очищены.")
            self.pass_in.clear()
            self.confirm_in.clear()
            return

        # 3. Email
        email = self.email_in.text().strip()
        if not (email.count('@') == 1 and email[0] != '@' and email[-1] != '@'):
            self.error_label.setText("Неверный формат Email")
            return

        # 4. Телефон
        raw_phone = self.phone_in.text().replace(' ', '')
        if (raw_phone.startswith('+7') and len(raw_phone) == 12) or (raw_phone.startswith('8') and len(raw_phone) == 11):
            phone = '+7' + raw_phone[1:] if raw_phone.startswith('8') else raw_phone
        else:
            self.error_label.setText("Формат телефона: +7 или 8 и 10 цифр")
            return

        # 5. Уникальность
        error = UserManager.check_exists(login, email, phone)
        if error:
            self.error_label.setText(error)
            return

        # Сохранение
        fio = self.fio_in.text() or "-"
        about = self.about_in.toPlainText().replace('\n', ' ') or "-"
        p_hash = UserManager.hash_password(pwd)

        with open(FILE_NAME, 'a', encoding='utf-8') as f:
            f.write(f"{login}\n{p_hash}\n{email}\n{phone}\n{fio}\n-\n{about}\n")

        QMessageBox.information(self, "Успех", "Регистрация завершена!")
        self.controller.setCurrentIndex(0)

class LoginWindow(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        layout = QVBoxLayout()
        layout.setSpacing(15)

        self.l_edit = QLineEdit(); self.l_edit.setPlaceholderText("Логин")
        self.p_edit = QLineEdit(); self.p_edit.setPlaceholderText("Пароль")
        self.p_edit.setEchoMode(QLineEdit.EchoMode.Password)
        
        btn = QPushButton("Войти")
        btn.setFixedHeight(35)
        btn.clicked.connect(self.try_login)
        
        layout.addWidget(QLabel("АВТОРИЗАЦИЯ", alignment=Qt.AlignmentFlag.AlignCenter))
        layout.addWidget(self.l_edit)
        layout.addWidget(self.p_edit)
        layout.addWidget(btn)
        layout.addWidget(QPushButton("Назад", clicked=lambda: controller.setCurrentIndex(0)))
        self.setLayout(layout)

    def try_login(self):
        login = self.l_edit.text()
        pw_hash = UserManager.hash_password(self.p_edit.text())
        users = UserManager.get_users_list()
        
        for u in users:
            if u[0] == login and u[1] == pw_hash:
                self.controller.main_app.info.setText(f"Пользователь: {login}\nEmail: {u[2]}\nТелефон: {u[3]}")
                self.controller.setCurrentIndex(3)
                return
        
        QMessageBox.critical(self, "Ошибка", "Неверный логин или пароль")

class AppController(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(400, 550)
        self.setWindowTitle("Система регистрации PyQt6")
        
        # Окно приветствия
        self.welcome = QWidget()
        w_lay = QVBoxLayout()
        title = QLabel("ДОБРО ПОЖАЛОВАТЬ")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        w_lay.addStretch()
        w_lay.addWidget(title)
        w_lay.addWidget(QPushButton("Войти в аккаунт", clicked=lambda: self.setCurrentIndex(2)))
        w_lay.addWidget(QPushButton("Создать аккаунт", clicked=lambda: self.setCurrentIndex(1)))
        w_lay.addStretch()
        self.welcome.setLayout(w_lay)

        # Окно заглушка
        self.main_app = QWidget()
        m_lay = QVBoxLayout()
        self.main_app.info = QLabel("")
        m_lay.addWidget(QLabel("ВХОД ВЫПОЛНЕН", styleSheet="font-size: 18px; color: green;"))
        m_lay.addWidget(self.main_app.info)
        m_lay.addWidget(QPushButton("Выйти", clicked=lambda: self.setCurrentIndex(0)))
        self.main_app.setLayout(m_lay)

        self.addWidget(self.welcome)           # 0
        self.addWidget(RegistrationWindow(self)) # 1
        self.addWidget(LoginWindow(self))        # 2
        self.addWidget(self.main_app)           # 3

if __name__ == "__main__":
    app = QApplication(sys.argv)
    # Немного стилей для красоты
    app.setStyleSheet("""
        QPushButton { height: 30px; font-size: 14px; }
        QLineEdit { height: 25px; padding: 5px; border: 1px solid #ccc; border-radius: 4px; }
    """)
    window = AppController()
    window.show()
    sys.exit(app.exec())
