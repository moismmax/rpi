import sys
from PyQt6 import QtWidgets
from radio import Ui_Form # Импорт вашего класса

class LunchApp(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_Form()
        self.ui.setupUi(self)
        self.setWindowTitle("Заказ бизнес-ланча")

        # Набор данных (по ТЗ: не менее 2 вариантов)
        self.menu_items = {
            "Первое (Суп)": ["Борщ", "Солянка"],
            "Второе (Горячее)": ["Плов", "Котлета с пюре"],
            "Салат": ["Цезарь", "Оливье"],
            "Десерт": ["Медовик", "Чизкейк"],
            "Напиток": ["Чай", "Кофе"]
        }

        # Список для хранения ссылок на объекты, чтобы не было AttributeError
        self.order_data = []

        # Динамически создаем интерфейс внутри вашего verticalLayout
        for cat_name, options in self.menu_items.items():
            group = QtWidgets.QGroupBox(cat_name)
            layout = QtWidgets.QVBoxLayout()
            
            # Чекбокс категории
            chk = QtWidgets.QCheckBox(f"Выбрать {cat_name.lower()}")
            layout.addWidget(chk)
            
            # Радиокнопки
            btns = []
            for opt in options:
                rb = QtWidgets.QRadioButton(opt)
                rb.setEnabled(False) # Выключены по умолчанию
                layout.addWidget(rb)
                btns.append(rb)
            
            # Выбираем первый вариант по умолчанию
            if btns: btns[0].setChecked(True)
            
            # Связываем активацию
            chk.toggled.connect(lambda checked, b_list=btns: [b.setEnabled(checked) for b in b_list])
            
            group.setLayout(layout)
            self.ui.verticalLayout.addWidget(group) # Добавляем в слой из radio.py
            
            # Сохраняем в список, а не в словарь Ui_Form
            self.order_data.append((chk, btns, cat_name))

        # Кнопка заказа
        self.btn_order = QtWidgets.QPushButton("Оформить заказ")
        self.btn_order.setMinimumHeight(40)
        self.btn_order.clicked.connect(self.process_order)
        self.ui.verticalLayout.addWidget(self.btn_order)

    def process_order(self):
        final_list = []
        for chk, btns, title in self.order_data:
            if chk.isChecked():
                selected = next((b.text() for b in btns if b.isChecked()), None)
                if selected:
                    final_list.append(f"{title}: {selected}")

        # Проверка условия задания (минимум 2 позиции)
        if len(final_list) < 2:
            QtWidgets.QMessageBox.warning(self, "Ошибка", "Выберите не менее двух блюд!")
        else:
            res = "\n".join(final_list)
            QtWidgets.QMessageBox.information(self, "Заказ", f"Ваш выбор:\n\n{res}")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = LunchApp()
    window.show()
    sys.exit(app.exec())
