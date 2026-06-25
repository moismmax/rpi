import sys
from PyQt6 import QtWidgets

class MyWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Задание 2")
        self.resize(320, 250)
        
        self.is_frozen = False  # Состояние заморозки
        self.count = 0
        
        # 1. Информационная надпись
        self.label = QtWidgets.QLabel("Все системы активны", self)
        self.label.setGeometry(10, 10, 280, 20)
        
        # 2. Кнопка движения
        self.btnMove = QtWidgets.QPushButton("Двигаюсь", self)
        self.btnMove.move(10, 40)
        self.btnMove.clicked.connect(self.move_btn_cyclic)
        
        # 3. Кнопка-счётчик
        self.btnCounter = QtWidgets.QPushButton(f"Счётчик: {self.count}", self)
        self.btnCounter.move(10, 80)
        self.btnCounter.clicked.connect(self.update_counter)
        
        # 4. Кнопки ДА/НЕТ
        self.btnYes = QtWidgets.QPushButton("ДА", self)
        self.btnYes.move(10, 200)
        self.btnNo = QtWidgets.QPushButton("НЕТ", self)
        self.btnNo.move(120, 200)
        self.btnYes.clicked.connect(self.identify_button)
        self.btnNo.clicked.connect(self.identify_button)

        # заморозка
        self.btnFreeze = QtWidgets.QPushButton("ЗАМОРОЗИТЬ ВСЁ", self)
        self.btnFreeze.setGeometry(10, 130, 280, 40)
        self.btnFreeze.clicked.connect(self.toggle_freeze)
        
        self.show()

    def toggle_freeze(self):
        self.is_frozen = not self.is_frozen
        
        # Список кнопок, на которые мы влияем
        buttons = [self.btnMove, self.btnCounter, self.btnYes, self.btnNo]
        
        if self.is_frozen:
            self.label.setText("СИСТЕМА ЗАБЛОКИРОВАНА")
            self.btnFreeze.setText("РАЗМОРОЗИТЬ")
            for btn in buttons:
                btn.setEnabled(False) # Выключаем кнопку
        else:
            self.label.setText("Система разблокирована")
            self.btnFreeze.setText("ЗАМОРОЗИТЬ ВСЁ")
            for btn in buttons:
                btn.setEnabled(True) # Включаем обратно

    def move_btn_cyclic(self):
        new_x = (self.btnMove.x() + 20) % self.width()
        self.btnMove.move(int(new_x), 40)

    def update_counter(self):
        self.count += 1
        self.btnCounter.setText(f"Счётчик: {self.count}")

    def identify_button(self):
        self.label.setText(f"Нажато: {self.sender().text()}")

app = QtWidgets.QApplication(sys.argv)
window = MyWindow()
sys.exit(app.exec())
