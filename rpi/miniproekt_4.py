import sys
from PyQt6 import QtWidgets, QtCore, QtGui

class DecisionHelper(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.settings = QtCore.QSettings("MyCompany", "DecisionHelperV4")
        raw_data = self.settings.value("all_data", {})
        self.data = dict(raw_data) if raw_data else {}
        
        self.init_ui()
        self.load_tabs()

    def init_ui(self):
        self.setWindowTitle("Помощник в принятии решений v4.0")
        self.resize(800, 600)
        
        # Главный макет
        self.main_layout = QtWidgets.QVBoxLayout(self)

        # --- ВЕРХНЯЯ ПАНЕЛЬ: Добавление новых вопросов ---
        top_panel = QtWidgets.QHBoxLayout()
        self.new_question_input = QtWidgets.QLineEdit()
        self.new_question_input.setPlaceholderText("Введите новый вопрос и нажмите Enter...")
        self.new_question_input.returnPressed.connect(self.add_new_tab)
        
        btn_add_tab = QtWidgets.QPushButton("+ Новый вопрос")
        btn_add_tab.clicked.connect(self.add_new_tab)
        
        top_panel.addWidget(self.new_question_input)
        top_panel.addWidget(btn_add_tab)
        self.main_layout.addLayout(top_panel)

        # --- ЦЕНТРАЛЬНАЯ ЧАСТЬ: Вкладки ---
        self.tabs = QtWidgets.QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_global_counter)
        self.main_layout.addWidget(self.tabs)

        # --- НИЖНЯЯ ПАНЕЛЬ: Статистика ---
        footer = QtWidgets.QHBoxLayout()
        self.lcd_counter = QtWidgets.QLCDNumber()
        self.lcd_counter.setDigitCount(2)
        self.lcd_counter.setFixedSize(50, 30)
        
        footer.addStretch()
        footer.addWidget(QtWidgets.QLabel("Всего аргументов в текущем вопросе:"))
        footer.addWidget(self.lcd_counter)
        self.main_layout.addLayout(footer)

    def create_question_widget(self, question_text):
        """Создает содержимое для одной вкладки (вопроса)"""
        widget = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(widget)

        # Группировка: Ввод аргумента и Чекбокс заморозки
        control_group = QtWidgets.QHBoxLayout()
        arg_input = QtWidgets.QLineEdit()
        arg_input.setPlaceholderText("Добавить аргумент...")
        
        btn_for = QtWidgets.QPushButton("ЗА")
        btn_for.setStyleSheet("background-color: #d4edda; font-weight: bold;")
        
        btn_against = QtWidgets.QPushButton("ПРОТИВ")
        btn_against.setStyleSheet("background-color: #f8d7da; font-weight: bold;")

        lock_check = QtWidgets.QCheckBox("Решение принято")
        lock_check.setToolTip("Замораживает редактирование списка")

        control_group.addWidget(arg_input, 1)
        control_group.addWidget(btn_for)
        control_group.addWidget(btn_against)
        control_group.addWidget(lock_check)
        layout.addLayout(control_group)

        # Группировка: Списки с боковыми кнопками управления
        lists_layout = QtWidgets.QHBoxLayout()
        
        # Списки
        lw_for = QtWidgets.QListWidget()
        lw_against = QtWidgets.QListWidget()
        
        # Создаем блоки со списками и их кнопками
        lists_layout.addLayout(self.create_list_with_tools(lw_for, "ЗА", "#28a745"))
        lists_layout.addLayout(self.create_list_with_tools(lw_against, "ПРОТИВ", "#dc3545"))
        
        layout.addLayout(lists_layout)

        # Логика кнопок
        btn_for.clicked.connect(lambda: self.add_item(question_text, arg_input, lw_for, "for"))
        btn_against.clicked.connect(lambda: self.add_item(question_text, arg_input, lw_against, "against"))
        
        # Логика заморозки
        def toggle_lock(state):
            is_locked = state == 2 # Qt.CheckState.Checked
            arg_input.setEnabled(not is_locked)
            btn_for.setEnabled(not is_locked)
            btn_against.setEnabled(not is_locked)
            lw_for.setEnabled(not is_locked)
            lw_against.setEnabled(not is_locked)
            # Сохраняем состояние
            self.data[question_text]["locked"] = is_locked
            self.save_to_settings()

        lock_check.stateChanged.connect(toggle_lock)

        # Загрузка данных если есть
        if question_text in self.data:
            lw_for.addItems(self.data[question_text].get("for", []))
            lw_against.addItems(self.data[question_text].get("against", []))
            if self.data[question_text].get("locked", False):
                lock_check.setChecked(True)

        return widget

    def create_list_with_tools(self, list_widget, label, color):
        """Создает вертикальный блок: Метка + (Список + Кнопки рядом)"""
        container = QtWidgets.QVBoxLayout()
        
        lbl = QtWidgets.QLabel(label)
        lbl.setStyleSheet(f"color: {color}; font-weight: bold;")
        container.addWidget(lbl)
        
        content = QtWidgets.QHBoxLayout()
        content.addWidget(list_widget)
        
        # Узкая колонка кнопок управления
        tools = QtWidgets.QVBoxLayout()
        btn_up = QtWidgets.QPushButton("↑")
        btn_down = QtWidgets.QPushButton("↓")
        btn_del = QtWidgets.QPushButton("×")
        
        for b in [btn_up, btn_down, btn_del]:
            b.setFixedWidth(25)
        
        btn_up.clicked.connect(lambda: self.move_item(list_widget, -1))
        btn_down.clicked.connect(lambda: self.move_item(list_widget, 1))
        btn_del.clicked.connect(lambda: self.delete_item(list_widget))
        
        tools.addWidget(btn_up)
        tools.addWidget(btn_down)
        tools.addStretch()
        tools.addWidget(btn_del)
        
        content.addLayout(tools)
        container.addLayout(content)
        return container

    def add_new_tab(self):
        title = self.new_question_input.text().strip()
        if title and title not in self.data:
            self.data[title] = {"for": [], "against": [], "locked": False}
            self.tabs.addTab(self.create_question_widget(title), title)
            self.new_question_input.clear()
            self.tabs.setCurrentIndex(self.tabs.count() - 1)
            self.save_to_settings()

    def load_tabs(self):
        for title in self.data.keys():
            self.tabs.addTab(self.create_question_widget(title), title)

    def add_item(self, q_text, input_field, list_widget, side):
        text = input_field.text().strip()
        if text:
            list_widget.addItem(text)
            input_field.clear()
            self.sync_question_data(q_text)

    def move_item(self, lw, direction):
        row = lw.currentRow()
        if row == -1: return
        new_row = row + direction
        if 0 <= new_row < lw.count():
            item = lw.takeItem(row)
            lw.insertItem(new_row, item)
            lw.setCurrentRow(new_row)
            self.sync_all_tabs()

    def delete_item(self, lw):
        item = lw.currentItem()
        if item:
            lw.takeItem(lw.row(item))
            self.sync_all_tabs()

    def sync_question_data(self, q_text):
        # Находим нужный виджет через индекс вкладки
        for i in range(self.tabs.count()):
            if self.tabs.tabText(i) == q_text:
                widget = self.tabs.widget(i)
                # Извлекаем QListWidgets (они вложены в лейауты)
                lists = widget.findChildren(QtWidgets.QListWidget)
                # Порядок создания: ЗА (0), ПРОТИВ (1)
                self.data[q_text]["for"] = [lists[0].item(j).text() for j in range(lists[0].count())]
                self.data[q_text]["against"] = [lists[1].item(j).text() for j in range(lists[1].count())]
                break
        self.save_to_settings()
        self.update_global_counter()

    def sync_all_tabs(self):
        for i in range(self.tabs.count()):
            self.sync_question_data(self.tabs.tabText(i))

    def close_tab(self, index):
        title = self.tabs.tabText(index)
        del self.data[title]
        self.tabs.removeTab(index)
        self.save_to_settings()

    def update_global_counter(self):
        idx = self.tabs.currentIndex()
        if idx != -1:
            q_text = self.tabs.tabText(idx)
            count = len(self.data[q_text]["for"]) + len(self.data[q_text]["against"])
            self.lcd_counter.display(count)
        else:
            self.lcd_counter.display(0)

    def save_to_settings(self):
        self.settings.setValue("all_data", self.data)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion") # Для одинакового вида на всех ОС
    window = DecisionHelper()
    window.show()
    sys.exit(app.exec())
