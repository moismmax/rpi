import sys
from PyQt6 import QtWidgets, QtCore

class DecisionHelper(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.settings = QtCore.QSettings("MyCompany", "DecisionHelperV2")
        
        # Загружаем данные (списки аргументов)
        self.list_for_data = self.settings.value("list_for", [])
        self.list_against_data = self.settings.value("list_against", [])
        self.current_question = self.settings.value("question", "")

        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Помощник в принятии решений v2.0")
        self.resize(600, 500)

        # Главный вертикальный слой
        main_layout = QVBoxLayout(self)

        # --- Блок вопроса ---
        main_layout.addWidget(QtWidgets.QLabel("Ваш вопрос/дилемма:"))
        self.question_input = QtWidgets.QLineEdit(self.current_question)
        self.question_input.setPlaceholderText("Например: Стоит ли покупать новый ноутбук?")
        self.question_input.textChanged.connect(self.save_question)
        main_layout.addWidget(self.question_input)

        # --- Блок ввода аргументов ---
        input_layout = QHBoxLayout()
        self.argument_input = QtWidgets.QLineEdit()
        self.argument_input.setPlaceholderText("Введите аргумент...")
        input_layout.addWidget(self.argument_input)
        
        btn_add_for = QtWidgets.QPushButton("Добавить ЗА")
        btn_add_for.setStyleSheet("background-color: #d4edda;")
        btn_add_for.clicked.connect(lambda: self.add_argument("for"))
        
        btn_add_against = QtWidgets.QPushButton("Добавить ПРОТИВ")
        btn_add_against.setStyleSheet("background-color: #f8d7da;")
        btn_add_against.clicked.connect(lambda: self.add_argument("against"))
        
        input_layout.addWidget(btn_add_for)
        input_layout.addWidget(btn_add_against)
        main_layout.addLayout(input_layout)

        # --- Блок списков ---
        lists_layout = QHBoxLayout()
        
        # Колонка ЗА
        vbox_for = QVBoxLayout()
        vbox_for.addWidget(QtWidgets.QLabel("Аргументы ЗА:"))
        self.list_widget_for = QtWidgets.QListWidget()
        self.list_widget_for.addItems(self.list_for_data)
        vbox_for.addWidget(self.list_widget_for)
        lists_layout.addLayout(vbox_for)

        # Колонка ПРОТИВ
        vbox_against = QVBoxLayout()
        vbox_against.addWidget(QtWidgets.QLabel("Аргументы ПРОТИВ:"))
        self.list_widget_against = QtWidgets.QListWidget()
        self.list_widget_against.addItems(self.list_against_data)
        vbox_against.addWidget(self.list_widget_against)
        lists_layout.addLayout(vbox_against)

        main_layout.addLayout(lists_layout)

        # --- Кнопки управления ---
        btn_reset = QtWidgets.QPushButton("Очистить всё")
        btn_reset.clicked.connect(self.reset_all)
        main_layout.addWidget(btn_reset)

    def add_argument(self, side):
        text = self.argument_input.text().strip()
        if not text:
            return

        if side == "for":
            self.list_widget_for.addItem(text)
            self.list_for_data.append(text)
            self.settings.setValue("list_for", self.list_for_data)
        else:
            self.list_widget_against.addItem(text)
            self.list_against_data.append(text)
            self.settings.setValue("list_against", self.list_against_data)
        
        self.argument_input.clear()

    def save_question(self, text):
        self.settings.setValue("question", text)

    def reset_all(self):
        self.list_widget_for.clear()
        self.list_widget_against.clear()
        self.question_input.clear()
        self.list_for_data = []
        self.list_against_data = []
        self.settings.clear() # Полная очистка QSettings

if __name__ == "__main__":
    from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout
    app = QtWidgets.QApplication(sys.argv)
    window = DecisionHelper()
    window.show()
    sys.exit(app.exec())
