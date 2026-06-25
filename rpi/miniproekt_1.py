import sys
from PyQt6 import QtWidgets, QtCore

class DecisionHelper(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        # Создаем объект настроек (Организация, Название приложения)
        self.settings = QtCore.QSettings("MyCompany", "DecisionHelper")
        
        # Загружаем данные: .value(ключ, значение_по_умолчанию, тип)
        self.count_for = int(self.settings.value("count_for", 0))
        self.count_against = int(self.settings.value("count_against", 0))
        
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Помощник v1.1 (QSettings)")
        self.resize(350, 150)

        self.label_for = QtWidgets.QLabel(f"Аргументов ЗА: {self.count_for}", self)
        self.label_for.setGeometry(20, 20, 150, 20)
        
        self.label_against = QtWidgets.QLabel(f"Аргументов ПРОТИВ: {self.count_against}", self)
        self.label_against.setGeometry(180, 20, 150, 20)

        self.btn_for = QtWidgets.QPushButton("ЗА (+)", self)
        self.btn_for.setGeometry(20, 50, 140, 40)
        self.btn_for.clicked.connect(lambda: self.update_stat("for"))

        self.btn_against = QtWidgets.QPushButton("ПРОТИВ (-)", self)
        self.btn_against.setGeometry(180, 50, 140, 40)
        self.btn_against.clicked.connect(lambda: self.update_stat("against"))

        self.btn_reset = QtWidgets.QPushButton("Сбросить всё", self)
        self.btn_reset.setGeometry(20, 100, 300, 30)
        self.btn_reset.clicked.connect(self.reset_all)

        self.show()

    def update_stat(self, side):
        if side == "for":
            self.count_for += 1
            self.label_for.setText(f"Аргументов ЗА: {self.count_for}")
            self.settings.setValue("count_for", self.count_for) # Мгновенное сохранение
        else:
            self.count_against += 1
            self.label_against.setText(f"Аргументов ПРОТИВ: {self.count_against}")
            self.settings.setValue("count_against", self.count_against)

    def reset_all(self):
        self.count_for = 0
        self.count_against = 0
        self.label_for.setText("Аргументов ЗА: 0")
        self.label_against.setText("Аргументов ПРОТИВ: 0")
        # Очищаем сохраненные данные
        self.settings.setValue("count_for", 0)
        self.settings.setValue("count_against", 0)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = DecisionHelper()
    sys.exit(app.exec())

