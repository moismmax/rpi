import sys
import os
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QCalendarWidget, QTimeEdit, QLineEdit, QPushButton, QListWidget

class Planner(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ежедневник")
        layout = QVBoxLayout(self)

        # Виджеты
        self.cal = QCalendarWidget()
        self.time = QTimeEdit()
        self.task = QLineEdit(placeholderText="Что нужно сделать?")
        self.add_btn = QPushButton("Добавить")
        self.lst = QListWidget()
        self.del_btn = QPushButton("Удалить")

        # Добавляем на экран
        layout.addWidget(self.cal)
        layout.addWidget(self.time)
        layout.addWidget(self.task)
        layout.addWidget(self.add_btn)
        layout.addWidget(self.lst)
        layout.addWidget(self.del_btn)

        # Кнопки
        self.add_btn.clicked.connect(self.add_event)
        self.del_btn.clicked.connect(self.delete_event)

        self.load_from_file()

    def add_event(self):
        date = self.cal.selectedDate().toString("yyyy-MM-dd")
        time = self.time.time().toString("HH:mm")
        text = self.task.text()
        
        if text:
            # Создаем строку и добавляем в список
            item = f"{date} {time} - {text}"
            self.lst.addItem(item)
            self.lst.sortItems() # Сортировка по алфавиту (дате)
            self.save_to_file()
            self.task.clear()

    def delete_event(self):
        # Удаляем выбранную строку
        for item in self.lst.selectedItems():
            self.lst.takeItem(self.lst.row(item))
        self.save_to_file()

    def save_to_file(self):
        # Сохраняем все строки из списка в файл
        with open("tasks.txt", "w", encoding="utf-8") as f:
            for i in range(self.lst.count()):
                f.write(self.lst.item(i).text() + "\n")

    def load_from_file(self):
        # Читаем файл при запуске
        if os.path.exists("tasks.txt"):
            with open("tasks.txt", "r", encoding="utf-8") as f:
                for line in f:
                    self.lst.addItem(line.strip())

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = Planner()
    win.show()
    sys.exit(app.exec())
