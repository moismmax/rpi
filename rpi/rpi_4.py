import os
import sys
from PyQt6 import QtWidgets, QtGui, QtCore, uic

# Класс приложения
class PhotoViewer(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Загружаем интерфейс напрямую из .ui файла (так удобнее для теста)
        # Если вы уже сконвертировали его, можно использовать: 
        # from ui_design import Ui_MainWindow; self.setupUi(self)
        try:
            uic.loadUi('viewer.ui', self)
        except Exception as e:
            print(f"Ошибка: Не найден файл viewer.ui\n{e}")
            sys.exit()

        # Данные
        self.folder_path = ""
        self.files = []
        self.current_index = 0
        
        # Таймер для слайд-шоу
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.next_image)

        # Добавляем кнопку "Открыть папку" в начало верстки
        self.btn_open = QtWidgets.QPushButton("📁 Открыть папку с фото")
        self.verticalLayout.insertWidget(0, self.btn_open)
        
        # Подключение кнопок к функциям
        self.btn_open.clicked.connect(self.select_folder)
        self.btn_first.clicked.connect(lambda: self.show_image(0))
        self.btn_last.clicked.connect(lambda: self.show_image(len(self.files) - 1))
        self.btn_next.clicked.connect(self.next_image)
        self.btn_prev.clicked.connect(self.prev_image)
        self.btn_slide.clicked.connect(self.toggle_slideshow)
        self.btn_rotate.clicked.connect(self.rotate_image)
        self.btn_delete.clicked.connect(self.delete_image)

        # Начальное состояние кнопок
        self.update_ui_state()

    def select_folder(self):
        """Выбор папки пользователем"""
        directory = QtWidgets.QFileDialog.getExistingDirectory(self, "Выберите папку")
        if directory:
            self.folder_path = directory
            self.files = [f for f in os.listdir(directory) 
                         if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp'))]
            if self.files:
                self.show_image(0)
            else:
                self.image_label.setText("В этой папке нет картинок")
                self.files = []
                self.update_ui_state()

    def show_image(self, index):
        """Отображение изображения по индексу"""
        if not self.files:
            return
            
        self.current_index = index
        path = os.path.join(self.folder_path, self.files[self.current_index])
        
        pixmap = QtGui.QPixmap(path)
        if not pixmap.isNull():
            # Умное масштабирование под размер метки
            scaled = pixmap.scaled(self.image_label.size(), 
                                  QtCore.Qt.AspectRatioMode.KeepAspectRatio, 
                                  QtCore.Qt.TransformationMode.SmoothTransformation)
            self.image_label.setPixmap(scaled)
            self.setWindowTitle(f"Просмотр: {self.files[self.current_index]}")
        
        self.update_ui_state()

    def update_ui_state(self):
        """Блокировка кнопок в зависимости от позиции"""
        has_images = len(self.files) > 0
        self.btn_first.setEnabled(has_images and self.current_index > 0)
        self.btn_prev.setEnabled(has_images and self.current_index > 0)
        self.btn_next.setEnabled(has_images and self.current_index < len(self.files) - 1)
        self.btn_last.setEnabled(has_images and self.current_index < len(self.files) - 1)
        self.btn_slide.setEnabled(has_images)
        self.btn_rotate.setEnabled(has_images)
        self.btn_delete.setEnabled(has_images)

    def next_image(self):
        if self.current_index < len(self.files) - 1:
            self.show_image(self.current_index + 1)
        elif self.timer.isActive():
            self.show_image(0) # Цикл в слайд-шоу

    def prev_image(self):
        if self.current_index > 0:
            self.show_image(self.current_index - 1)

    def toggle_slideshow(self):
        if self.timer.isActive():
            self.timer.stop()
            self.btn_slide.setText("▶ Слайд-шоу")
        else:
            self.timer.start(1500) # Скорость 1.5 сек
            self.btn_slide.setText("⏹ Стоп")

    def rotate_image(self):
        if not self.files: return
        path = os.path.join(self.folder_path, self.files[self.current_index])
        
        pixmap = QtGui.QPixmap(path)
        transform = QtGui.QTransform().rotate(90)
        new_pixmap = pixmap.transformed(transform)
        new_pixmap.save(path) # Перезапись файла
        self.show_image(self.current_index)

    def delete_image(self):
        if not self.files: return
        
        path = os.path.join(self.folder_path, self.files[self.current_index])
        # Запрос подтверждения
        msg = QtWidgets.QMessageBox.question(self, "Удаление", f"Удалить файл {self.files[self.current_index]}?")
        
        if msg == QtWidgets.QMessageBox.StandardButton.Yes:
            try:
                # ВАЖНО: сначала убираем картинку из QLabel, чтобы файл не был занят системой
                self.image_label.clear() 
                os.remove(path)
                self.files.pop(self.current_index)
                
                if self.files:
                    new_idx = min(self.current_index, len(self.files) - 1)
                    self.show_image(new_idx)
                else:
                    self.image_label.setText("Папка пуста")
                    self.update_ui_state()
            except Exception as e:
                QtWidgets.QMessageBox.critical(self, "Ошибка", f"Не удалось удалить: {e}")

    def resizeEvent(self, event):
        """Перерисовка картинки при изменении размера окна"""
        if self.files:
            self.show_image(self.current_index)
        super().resizeEvent(event)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = PhotoViewer()
    window.show()
    sys.exit(app.exec())
