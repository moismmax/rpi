import sys
from PyQt6 import QtWidgets, QtCore

class DecisionHelper(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        # Имя настроек изменено для чистого теста (можно вернуть старое)
        self.settings = QtCore.QSettings("MyCompany", "DecisionHelperV3_Fixed")
        # Безопасная загрузка данных
        raw_data = self.settings.value("all_data", {})
        self.data = dict(raw_data) if raw_data else {}
        
        self.init_ui()
        self.load_questions_to_combo()

    def init_ui(self):
        self.setWindowTitle("Помощник в принятии решений v3.0")
        self.resize(700, 600)
        main_layout = QtWidgets.QVBoxLayout(self)

        # --- Блок выбора вопроса ---
        header_layout = QtWidgets.QHBoxLayout()
        self.combo_questions = QtWidgets.QComboBox()
        self.combo_questions.setEditable(True)
        self.combo_questions.setPlaceholderText("Выберите или введите новый вопрос...")
        # Соединяем только один раз
        self.combo_questions.currentTextChanged.connect(self.switch_question)
        
        self.lcd_counter = QtWidgets.QLCDNumber()
        self.lcd_counter.setDigitCount(2)
        self.lcd_counter.setFixedSize(60, 40)

        header_layout.addWidget(QtWidgets.QLabel("Вопрос:"))
        header_layout.addWidget(self.combo_questions, 1)
        header_layout.addWidget(QtWidgets.QLabel("Всего:"))
        header_layout.addWidget(self.lcd_counter)
        main_layout.addLayout(header_layout)

        # --- Блок ввода ---
        input_layout = QtWidgets.QHBoxLayout()
        self.argument_input = QtWidgets.QLineEdit()
        self.argument_input.setPlaceholderText("Введите аргумент...")
        
        btn_add_for = QtWidgets.QPushButton("ЗА")
        btn_add_for.setStyleSheet("background-color: #d4edda;")
        btn_add_for.clicked.connect(lambda: self.add_argument("for"))
        
        btn_add_against = QtWidgets.QPushButton("ПРОТИВ")
        btn_add_against.setStyleSheet("background-color: #f8d7da;")
        btn_add_against.clicked.connect(lambda: self.add_argument("against"))
        
        input_layout.addWidget(self.argument_input)
        input_layout.addWidget(btn_add_for)
        input_layout.addWidget(btn_add_against)
        main_layout.addLayout(input_layout)

        # --- Списки ---
        lists_layout = QtWidgets.QHBoxLayout()
        self.list_for = self.create_list_section("Аргументы ЗА", lists_layout)
        self.list_against = self.create_list_section("Аргументы ПРОТИВ", lists_layout)
        main_layout.addLayout(lists_layout)

        btn_delete = QtWidgets.QPushButton("Удалить текущий вопрос")
        btn_delete.clicked.connect(self.delete_current_question)
        main_layout.addWidget(btn_delete)

    def create_list_section(self, label, parent_layout):
        vbox = QtWidgets.QVBoxLayout()
        vbox.addWidget(QtWidgets.QLabel(label))
        lw = QtWidgets.QListWidget()
        vbox.addWidget(lw)
        
        btn_layout = QtWidgets.QHBoxLayout()
        btn_up = QtWidgets.QPushButton("↑")
        btn_down = QtWidgets.QPushButton("↓")
        btn_up.clicked.connect(lambda: self.move_item(lw, -1))
        btn_down.clicked.connect(lambda: self.move_item(lw, 1))
        btn_layout.addWidget(btn_up)
        btn_layout.addWidget(btn_down)
        vbox.addLayout(btn_layout)
        parent_layout.addLayout(vbox)
        return lw

    def load_questions_to_combo(self):
        self.combo_questions.blockSignals(True)
        self.combo_questions.clear()
        self.combo_questions.addItems(self.data.keys())
        self.combo_questions.setCurrentIndex(-1)
        self.combo_questions.blockSignals(False)

    def switch_question(self, text):
        self.list_for.clear()
        self.list_against.clear()
        if text in self.data:
            self.list_for.addItems(self.data[text].get("for", []))
            self.list_against.addItems(self.data[text].get("against", []))
        self.update_lcd()

    def add_argument(self, side):
        question = self.combo_questions.currentText().strip()
        text = self.argument_input.text().strip()
        if not text or not question: return

        if question not in self.data:
            self.data[question] = {"for": [], "against": []}
            self.combo_questions.blockSignals(True)
            self.combo_questions.addItem(question)
            self.combo_questions.blockSignals(False)

        if side == "for":
            self.list_for.addItem(text)
        else:
            self.list_against.addItem(text)
            
        self.sync_data_from_ui()
        self.argument_input.clear()

    def move_item(self, lw, direction):
        row = lw.currentRow()
        if row == -1: return
        new_row = row + direction
        if 0 <= new_row < lw.count():
            item = lw.takeItem(row)
            lw.insertItem(new_row, item)
            lw.setCurrentRow(new_row)
            self.sync_data_from_ui()

    def sync_data_from_ui(self):
        q = self.combo_questions.currentText()
        if q:
            if q not in self.data: self.data[q] = {"for": [], "against": []}
            self.data[q]["for"] = [self.list_for.item(i).text() for i in range(self.list_for.count())]
            self.data[q]["against"] = [self.list_against.item(i).text() for i in range(self.list_against.count())]
            self.settings.setValue("all_data", self.data)
            self.update_lcd()

    def update_lcd(self):
        self.lcd_counter.display(self.list_for.count() + self.list_against.count())

    def delete_current_question(self):
        q = self.combo_questions.currentText()
        if q in self.data:
            del self.data[q]
            self.settings.setValue("all_data", self.data)
            
            self.combo_questions.blockSignals(True)
            idx = self.combo_questions.currentIndex()
            self.combo_questions.removeItem(idx)
            self.combo_questions.setEditText("")
            self.combo_questions.blockSignals(False)
            
            self.list_for.clear()
            self.list_against.clear()
            self.update_lcd()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = DecisionHelper()
    window.show()
    sys.exit(app.exec())
