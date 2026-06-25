import sys
import copy
from PyQt6 import QtWidgets, QtCore, QtGui

# --- ОКНО АВТОРИЗАЦИИ ---
class LoginDialog(QtWidgets.QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Вход в систему")
        self.setFixedSize(300, 150)
        layout = QtWidgets.QVBoxLayout(self)
        self.label = QtWidgets.QLabel("Введите имя пользователя:")
        self.username_input = QtWidgets.QLineEdit()
        self.btn_login = QtWidgets.QPushButton("Войти")
        self.btn_login.clicked.connect(self.handle_login)
        layout.addWidget(self.label); layout.addWidget(self.username_input); layout.addWidget(self.btn_login)
        self.user_id = None

    def handle_login(self):
        user = self.username_input.text().strip()
        if user: self.user_id = user; self.accept()
        else: QtWidgets.QMessageBox.warning(self, "Ошибка", "Имя не может быть пустым!")

# --- ОСНОВНОЕ ПРИЛОЖЕНИЕ ---
class DecisionHelper(QtWidgets.QMainWindow):
    def __init__(self, user_id="DefaultUser"):
        super().__init__()
        self.user_id = user_id
        self.settings = QtCore.QSettings("DecisionApp", f"User_{user_id}")
        raw_data = self.settings.value("all_data", {})
        self.data = dict(raw_data) if raw_data else {}
        self.history = []
        self.init_ui()
        self.load_tabs()

    def init_ui(self):
        self.setWindowTitle(f"Decision Helper v5.2 — [{self.user_id}]")
        self.resize(900, 600)
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("Файл")
        new_act = QtGui.QAction("Новый вопрос", self)
        new_act.setShortcut("Ctrl+N")
        new_act.triggered.connect(self.add_new_tab_dialog)
        file_menu.addAction(new_act)
        
        edit_menu = menubar.addMenu("Правка")
        undo_act = QtGui.QAction("Отменить действие", self)
        undo_act.setShortcut("Ctrl+Z")
        undo_act.triggered.connect(self.undo_action)
        edit_menu.addAction(undo_act)

        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QtWidgets.QVBoxLayout(central_widget)
        
        self.tabs = QtWidgets.QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab_confirm)
        self.tabs.currentChanged.connect(self.update_global_counter)
        self.tabs.tabBar().setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        self.tabs.tabBar().customContextMenuRequested.connect(self.show_tab_context_menu)
        self.main_layout.addWidget(self.tabs)

        footer = QtWidgets.QHBoxLayout()
        self.lcd_counter = QtWidgets.QLCDNumber()
        footer.addStretch(); footer.addWidget(QtWidgets.QLabel("Аргументов:")); footer.addWidget(self.lcd_counter)
        self.main_layout.addLayout(footer)

        # --- ГОРЯЧАЯ КЛАВИША Shift + Del для удаления вкладки ---
        self.shortcut_del_tab = QtGui.QShortcut(QtGui.QKeySequence("Shift+Delete"), self)
        self.shortcut_del_tab.activated.connect(lambda: self.close_tab_confirm(self.tabs.currentIndex()))

    def save_history(self):
        self.history.append(copy.deepcopy(self.data))
        if len(self.history) > 50: self.history.pop(0)

    def load_tabs(self):
        for title in self.data:
            self.tabs.addTab(self.create_question_widget(title), title)
        self.update_global_counter()

    def save_to_settings(self):
        self.settings.setValue("all_data", self.data)

    def update_global_counter(self):
        idx = self.tabs.currentIndex()
        if idx == -1: self.lcd_counter.display(0); return
        title = self.tabs.tabText(idx)
        d = self.data.get(title, {})
        self.lcd_counter.display(len(d.get("for", [])) + len(d.get("against", [])))

    def create_question_widget(self, q_text):
        widget = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(widget)
        input_row = QtWidgets.QHBoxLayout()
        arg_input = QtWidgets.QLineEdit(placeholderText="Введите аргумент...")
        btn_for = QtWidgets.QPushButton("ЗА"); btn_against = QtWidgets.QPushButton("ПРОТИВ")
        input_row.addWidget(arg_input, 1); input_row.addWidget(btn_for); input_row.addWidget(btn_against)
        layout.addLayout(input_row)

        lists_layout = QtWidgets.QHBoxLayout()
        lw_for = self.setup_list_widget(q_text, "lw_for")
        lw_against = self.setup_list_widget(q_text, "lw_against")
        lists_layout.addWidget(self.wrap_list(lw_for, "ЗА", "green"))
        lists_layout.addWidget(self.wrap_list(lw_against, "ПРОТИВ", "red"))
        layout.addLayout(lists_layout)

        btn_for.clicked.connect(lambda: self.add_item(q_text, arg_input, lw_for))
        btn_against.clicked.connect(lambda: self.add_item(q_text, arg_input, lw_against))
        
        lw_for.addItems(self.data[q_text]["for"])
        lw_against.addItems(self.data[q_text]["against"])
        return widget

    def setup_list_widget(self, q_text, obj_name):
        lw = QtWidgets.QListWidget()
        lw.setObjectName(obj_name)
        lw.setDragEnabled(True); lw.setAcceptDrops(True)
        lw.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        lw.customContextMenuRequested.connect(lambda pos: self.show_item_context_menu(pos, lw, q_text))
        lw.dropEvent = lambda e: self.handle_drop(e, lw, q_text)
        lw.installEventFilter(self)
        return lw

    def show_item_context_menu(self, pos, lw, q_text):
        item = lw.itemAt(pos)
        if not item: return
        menu = QtWidgets.QMenu()
        edit_act = menu.addAction("Переименовать аргумент")
        del_act = menu.addAction("Удалить аргумент")
        action = menu.exec(lw.mapToGlobal(pos))
        if action == edit_act:
            text, ok = QtWidgets.QInputDialog.getText(self, "Правка", "Новый текст:", text=item.text())
            if ok and text.strip():
                self.save_history(); item.setText(text.strip()); self.sync_data(q_text)
        elif action == del_act:
            self.delete_item_confirm(lw, q_text)

    def show_tab_context_menu(self, pos):
        idx = self.tabs.tabBar().tabAt(pos)
        if idx == -1: return
        menu = QtWidgets.QMenu()
        rename_act = menu.addAction("Переименовать вкладку")
        del_act = menu.addAction("Удалить вкладку")
        action = menu.exec(self.tabs.tabBar().mapToGlobal(pos))
        if action == rename_act:
            old_title = self.tabs.tabText(idx)
            new_title, ok = QtWidgets.QInputDialog.getText(self, "Переименование", "Новое название:", text=old_title)
            if ok and new_title.strip() and new_title != old_title:
                self.save_history()
                self.data[new_title] = self.data.pop(old_title)
                self.tabs.setTabText(idx, new_title)
                self.save_to_settings()
        elif action == del_act:
            self.close_tab_confirm(idx)

    def handle_drop(self, event, target_lw, q_text):
        if event.source() != target_lw:
            if QtWidgets.QMessageBox.question(self, "Перенос", "Переместить?") != QtWidgets.QMessageBox.StandardButton.Yes:
                event.ignore(); return
        self.save_history()
        QtWidgets.QListWidget.dropEvent(target_lw, event)
        self.sync_data(q_text)

    def wrap_list(self, lw, title, color):
        container = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(container)
        lbl = QtWidgets.QLabel(f"<b>{title}</b>"); lbl.setStyleSheet(f"color: {color};")
        lay.addWidget(lbl); lay.addWidget(lw)
        return container

    def sync_data(self, q_text):
        widget = self.tabs.currentWidget()
        if not widget: return
        lw_f = widget.findChild(QtWidgets.QListWidget, "lw_for")
        lw_a = widget.findChild(QtWidgets.QListWidget, "lw_against")
        self.data[q_text]["for"] = [lw_f.item(i).text() for i in range(lw_f.count())]
        self.data[q_text]["against"] = [lw_a.item(i).text() for i in range(lw_a.count())]
        self.save_to_settings(); self.update_global_counter()

    def delete_item_confirm(self, lw, q_text):
        if QtWidgets.QMessageBox.question(self, "Удаление", "Удалить выбранный аргумент?") == QtWidgets.QMessageBox.StandardButton.Yes:
            self.save_history(); lw.takeItem(lw.currentRow()); self.sync_data(q_text)

    def add_item(self, q_text, line_edit, lw):
        val = line_edit.text().strip()
        if val: self.save_history(); lw.addItem(val); line_edit.clear(); self.sync_data(q_text)

    def add_new_tab_dialog(self):
        text, ok = QtWidgets.QInputDialog.getText(self, "Новый вопрос", "Введите тему вопроса:")
        if ok and text.strip() and text not in self.data:
            self.save_history()
            self.data[text] = {"for": [], "against": [], "locked": False}
            self.tabs.addTab(self.create_question_widget(text), text)
            self.save_to_settings()

    def close_tab_confirm(self, index):
        if index == -1: return
        title = self.tabs.tabText(index)
        if QtWidgets.QMessageBox.question(self, "Удаление", f"Удалить всю вкладку '{title}'?") == QtWidgets.QMessageBox.StandardButton.Yes:
            self.save_history(); del self.data[title]; self.tabs.removeTab(index); self.save_to_settings()

    def undo_action(self):
        if not self.history: return
        self.data = self.history.pop(); self.save_to_settings()
        self.tabs.clear(); self.load_tabs()

    def eventFilter(self, source, event):
        if event.type() == QtCore.QEvent.Type.KeyPress and event.key() == QtCore.Qt.Key.Key_Delete:
            if isinstance(source, QtWidgets.QListWidget) and source.currentItem():
                self.delete_item_confirm(source, self.tabs.tabText(self.tabs.currentIndex()))
                return True
        return super().eventFilter(source, event)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    login = LoginDialog()
    if login.exec() == QtWidgets.QDialog.DialogCode.Accepted:
        window = DecisionHelper(user_id=login.user_id)
        window.show()
        sys.exit(app.exec())
