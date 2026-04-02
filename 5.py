import sys
import json
import os

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QMessageBox, QLabel
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class TodoApp(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(" Мой список дел")
        self.setGeometry(300, 150, 480, 650)

        self.setStyleSheet(self.styles())

        main_layout = QVBoxLayout()

        # Заголовок
        self.title = QLabel(" Список задач")
        self.title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Поле ввода
        self.input = QLineEdit()
        self.input.setPlaceholderText("Добавить новую задачу...")
        self.input.returnPressed.connect(self.add_task)

        # Кнопки
        btn_layout = QHBoxLayout()

        self.add_btn = QPushButton("Добавить")
        self.add_btn.clicked.connect(self.add_task)

        self.del_btn = QPushButton("Удалить")
        self.del_btn.clicked.connect(self.delete_task)

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.del_btn)

        # Список задач
        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self.toggle_task)

        # Кнопка очистки
        self.clear_btn = QPushButton("Очистить выполненные")
        self.clear_btn.clicked.connect(self.clear_completed)

        # Счётчик
        self.counter = QLabel("")
        self.counter.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Добавляем в layout
        main_layout.addWidget(self.title)
        main_layout.addWidget(self.input)
        main_layout.addLayout(btn_layout)
        main_layout.addWidget(self.list_widget)
        main_layout.addWidget(self.clear_btn)
        main_layout.addWidget(self.counter)

        self.setLayout(main_layout)

        # Загрузка данных
        self.load_tasks()

    #  Добавление задачи
    def add_task(self):
        text = self.input.text().strip()

        if not text:
            QMessageBox.warning(self, "Ошибка", "Введите задачу!")
            return

        item = QListWidgetItem(text)
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Unchecked)

        self.list_widget.addItem(item)
        self.input.clear()

        self.save_tasks()
        self.update_counter()

    #  Удаление задачи
    def delete_task(self):
        row = self.list_widget.currentRow()

        if row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите задачу!")
            return

        self.list_widget.takeItem(row)

        self.save_tasks()
        self.update_counter()

    #  Переключение статуса
    def toggle_task(self, item):
        if item.checkState() == Qt.CheckState.Checked:
            font = QFont()
            font.setStrikeOut(True)
            item.setFont(font)
            item.setForeground(Qt.GlobalColor.gray)
        else:
            font = QFont()
            font.setStrikeOut(False)
            item.setFont(font)
            item.setForeground(Qt.GlobalColor.white)

        self.save_tasks()
        self.update_counter()

    #  Очистка выполненных
    def clear_completed(self):
        for i in reversed(range(self.list_widget.count())):
            item = self.list_widget.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                self.list_widget.takeItem(i)

        self.save_tasks()
        self.update_counter()

    #  Счётчик
    def update_counter(self):
        total = self.list_widget.count()
        done = 0

        for i in range(total):
            if self.list_widget.item(i).checkState() == Qt.CheckState.Checked:
                done += 1

        self.counter.setText(f"Выполнено: {done} из {total}")

    #  Сохранение
    def save_tasks(self):
        tasks = []

        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            tasks.append({
                "text": item.text(),
                "done": item.checkState() == Qt.CheckState.Checked
            })

        with open("tasks.json", "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False, indent=4)

    #  Загрузка
    def load_tasks(self):
        if not os.path.exists("tasks.json"):
            return

        with open("tasks.json", "r", encoding="utf-8") as f:
            tasks = json.load(f)

        for task in tasks:
            item = QListWidgetItem(task["text"])
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)

            if task["done"]:
                item.setCheckState(Qt.CheckState.Checked)
                font = QFont()
                font.setStrikeOut(True)
                item.setFont(font)
                item.setForeground(Qt.GlobalColor.gray)
            else:
                item.setCheckState(Qt.CheckState.Unchecked)

            self.list_widget.addItem(item)

        self.update_counter()

    #  Стили
    def styles(self):
        return """
        QWidget {
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #141e30,
                stop:1 #243b55
            );
            color: white;
            font-family: Arial;
        }

        QLabel {
            margin-bottom: 10px;
            font-size: 14px;
        }

        QLineEdit {
            padding: 10px;
            border-radius: 10px;
            border: none;
            background-color: rgba(255,255,255,0.1);
            font-size: 14px;
        }

        QPushButton {
            padding: 10px;
            border-radius: 10px;
            background-color: #00c6ff;
            font-weight: bold;
        }

        QPushButton:hover {
            background-color: #0072ff;
        }

        QListWidget {
            margin-top: 10px;
            border: none;
        }

        QListWidget::item {
            padding: 10px;
            margin: 6px;
            border-radius: 10px;
            background-color: rgba(255,255,255,0.08);
        }

        QListWidget::item:selected {
            background-color: rgba(0,198,255,0.5);
        }
        """


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TodoApp()
    window.show()
    sys.exit(app.exec())