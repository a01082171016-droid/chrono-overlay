#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyQt6 Modern Schedule Overlay
Sleek, transparent, draggable floating desktop widget for Linux/X11/Wayland.
"""

import sys
import os
import json
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QScrollArea, QFrame,
    QProgressBar, QGraphicsDropShadowEffect, QMenu
)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QColor, QFont, QIcon

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(APP_DIR, "schedule.json")

class TaskWidget(QFrame):
    def __init__(self, task, on_toggle, on_delete, parent=None):
        super().__init__(parent)
        self.task = task
        self.on_toggle = on_toggle
        self.on_delete = on_delete
        self.init_ui()

    def init_ui(self):
        self.setObjectName("taskCard")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(8)

        # Checkbox Button
        self.btn_check = QPushButton("✔" if self.task.get("completed") else "")
        self.btn_check.setFixedSize(22, 22)
        self.btn_check.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_check.setObjectName("checkBtnDone" if self.task.get("completed") else "checkBtn")
        self.btn_check.clicked.connect(lambda: self.on_toggle(self.task["id"]))
        layout.addWidget(self.btn_check)

        # Time Badge
        if self.task.get("time"):
            lbl_time = QLabel(self.task["time"])
            lbl_time.setObjectName("timeBadge")
            layout.addWidget(lbl_time)

        # Task Text
        self.lbl_text = QLabel(self.task.get("text", ""))
        self.lbl_text.setObjectName("taskTextDone" if self.task.get("completed") else "taskText")
        self.lbl_text.setWordWrap(True)
        layout.addWidget(self.lbl_text, 1)

        # Delete Button
        self.btn_del = QPushButton("×")
        self.btn_del.setFixedSize(20, 20)
        self.btn_del.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_del.setObjectName("delBtn")
        self.btn_del.clicked.connect(lambda: self.on_delete(self.task["id"]))
        layout.addWidget(self.btn_del)


class ScheduleOverlay(QMainWindow):
    def __init__(self):
        super().__init__()
        self.data_path = DATA_PATH
        self.load_data()
        self.is_topmost = True
        self.init_ui()

    def load_data(self):
        if os.path.exists(self.data_path):
            try:
                with open(self.data_path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
                    return
            except Exception:
                pass
        self.data = {
            "title": "План на день",
            "tasks": [
                {"id": 1, "time": "09:00", "text": "Утреннее планирование", "completed": False},
                {"id": 2, "time": "10:00", "text": "Фокусная разработка", "completed": False},
                {"id": 3, "time": "13:00", "text": "Обед и отдых", "completed": False},
                {"id": 4, "time": "15:00", "text": "Тестирование и исправления", "completed": False}
            ]
        }

    def save_data(self):
        try:
            with open(self.data_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def init_ui(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(360, 520)

        # Position in top-right corner
        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - self.width() - 25, 40)

        # Main Container
        self.central_widget = QWidget(self)
        self.central_widget.setObjectName("centralWidget")
        self.setCentralWidget(self.central_widget)

        main_layout = QVBoxLayout(self.central_widget)
        main_layout.setContentsMargins(14, 12, 14, 12)
        main_layout.setSpacing(10)

        # Titlebar
        title_bar = QHBoxLayout()
        title_bar.setSpacing(6)

        lbl_icon = QLabel("📅")
        lbl_icon.setStyleSheet("font-size: 15px;")
        title_bar.addWidget(lbl_icon)

        lbl_title = QLabel(self.data.get("title", "План на день"))
        lbl_title.setObjectName("windowTitle")
        title_bar.addWidget(lbl_title, 1)

        btn_pin = QPushButton("📌")
        btn_pin.setFixedSize(24, 24)
        btn_pin.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_pin.setObjectName("titleBtn")
        btn_pin.clicked.connect(self.toggle_pin)
        title_bar.addWidget(btn_pin)

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(24, 24)
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.setObjectName("closeBtn")
        btn_close.clicked.connect(self.close)
        title_bar.addWidget(btn_close)

        main_layout.addLayout(title_bar)

        # Progress
        self.lbl_progress = QLabel("0 / 0 выполнено")
        self.lbl_progress.setObjectName("progressText")
        main_layout.addWidget(self.lbl_progress)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(5)
        self.progress_bar.setTextVisible(False)
        main_layout.addWidget(self.progress_bar)

        # Scroll Area for tasks
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.tasks_content = QWidget()
        self.tasks_layout = QVBoxLayout(self.tasks_content)
        self.tasks_layout.setContentsMargins(0, 0, 0, 0)
        self.tasks_layout.setSpacing(6)
        self.tasks_layout.addStretch()

        self.scroll.setWidget(self.tasks_content)
        main_layout.addWidget(self.scroll, 1)

        # Quick Add Box
        add_box = QHBoxLayout()
        add_box.setSpacing(6)

        self.input_time = QLineEdit()
        self.input_time.setPlaceholderText("Время")
        self.input_time.setFixedWidth(60)
        self.input_time.setObjectName("inputBox")
        self.input_time.setText(datetime.now().strftime("%H:%M"))
        add_box.addWidget(self.input_time)

        self.input_text = QLineEdit()
        self.input_text.setPlaceholderText("Новая задача...")
        self.input_text.setObjectName("inputBox")
        self.input_text.returnPressed.connect(self.add_task)
        add_box.addWidget(self.input_text, 1)

        btn_add = QPushButton("＋")
        btn_add.setFixedSize(32, 32)
        btn_add.setObjectName("addBtn")
        btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add.clicked.connect(self.add_task)
        add_box.addWidget(btn_add)

        main_layout.addLayout(add_box)

        # Bottom clear bar
        btn_clear = QPushButton("Очистить выполненные")
        btn_clear.setObjectName("clearBtn")
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.clicked.connect(self.clear_completed)
        main_layout.addWidget(btn_clear)

        # Apply Stylesheet
        self.apply_styles()
        self.refresh_tasks()

        self._old_pos = None

    def apply_styles(self):
        self.setStyleSheet("""
            QWidget#centralWidget {
                background-color: rgba(24, 25, 38, 0.95);
                border: 1px solid #494d64;
                border-radius: 12px;
            }
            QLabel#windowTitle {
                color: #cad3f5;
                font-size: 13px;
                font-weight: bold;
            }
            QLabel#progressText {
                color: #8087a2;
                font-size: 11px;
            }
            QProgressBar {
                background-color: #363a4f;
                border-radius: 2px;
                border: none;
            }
            QProgressBar::chunk {
                background-color: #a6da95;
                border-radius: 2px;
            }
            QFrame#taskCard {
                background-color: #24273a;
                border: 1px solid #363a4f;
                border-radius: 8px;
            }
            QFrame#taskCard:hover {
                background-color: #2e324a;
            }
            QPushButton#checkBtn {
                background-color: #1e2030;
                border: 1px solid #5b6078;
                border-radius: 4px;
                color: #a6da95;
            }
            QPushButton#checkBtnDone {
                background-color: #a6da95;
                border: 1px solid #a6da95;
                border-radius: 4px;
                color: #181926;
                font-weight: bold;
            }
            QLabel#timeBadge {
                background-color: #363a4f;
                color: #8aadf4;
                border-radius: 4px;
                padding: 2px 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QLabel#taskText {
                color: #cad3f5;
                font-size: 12px;
            }
            QLabel#taskTextDone {
                color: #6e738d;
                font-size: 12px;
                text-decoration: line-through;
            }
            QPushButton#delBtn {
                background: transparent;
                border: none;
                color: #6e738d;
                font-size: 14px;
            }
            QPushButton#delBtn:hover {
                color: #ed8796;
            }
            QPushButton#titleBtn {
                background: transparent;
                border: none;
                color: #8aadf4;
                font-size: 12px;
            }
            QPushButton#closeBtn {
                background: transparent;
                border: none;
                color: #ed8796;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton#closeBtn:hover {
                background-color: #ed8796;
                color: #181926;
                border-radius: 4px;
            }
            QLineEdit#inputBox {
                background-color: #1e2030;
                border: 1px solid #363a4f;
                border-radius: 6px;
                color: #cad3f5;
                padding: 4px 8px;
                font-size: 11px;
            }
            QLineEdit#inputBox:focus {
                border: 1px solid #8aadf4;
            }
            QPushButton#addBtn {
                background-color: #8aadf4;
                border: none;
                border-radius: 6px;
                color: #181926;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton#addBtn:hover {
                background-color: #7dc4e4;
            }
            QPushButton#clearBtn {
                background: transparent;
                border: none;
                color: #6e738d;
                font-size: 11px;
                padding: 4px;
            }
            QPushButton#clearBtn:hover {
                color: #cad3f5;
            }
            QScrollBar:vertical {
                background: transparent;
                width: 6px;
            }
            QScrollBar::handle:vertical {
                background: #494d64;
                border-radius: 3px;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self._old_pos is not None:
            delta = event.globalPosition().toPoint() - self._old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self._old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self._old_pos = None

    def toggle_pin(self):
        self.is_topmost = not self.is_topmost
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self.is_topmost)
        self.show()

    def refresh_tasks(self):
        # Clear layout except stretch
        while self.tasks_layout.count() > 1:
            item = self.tasks_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        tasks = self.data.get("tasks", [])
        total = len(tasks)
        done = sum(1 for t in tasks if t.get("completed"))

        self.lbl_progress.setText(f"{done} из {total} выполнено ({int(done/total*100) if total else 0}%)")
        self.progress_bar.setValue(int(done/total*100) if total else 0)

        for task in tasks:
            widget = TaskWidget(task, self.toggle_task, self.delete_task)
            self.tasks_layout.insertWidget(self.tasks_layout.count() - 1, widget)

    def toggle_task(self, task_id):
        for t in self.data.get("tasks", []):
            if t["id"] == task_id:
                t["completed"] = not t.get("completed", False)
                break
        self.save_data()
        self.refresh_tasks()

    def delete_task(self, task_id):
        self.data["tasks"] = [t for t in self.data.get("tasks", []) if t["id"] != task_id]
        self.save_data()
        self.refresh_tasks()

    def add_task(self):
        text = self.input_text.text().strip()
        time_str = self.input_time.text().strip()
        if text:
            max_id = max([t.get("id", 0) for t in self.data["tasks"]], default=0)
            self.data["tasks"].append({
                "id": max_id + 1,
                "time": time_str,
                "text": text,
                "completed": False
            })
            self.input_text.clear()
            self.save_data()
            self.refresh_tasks()

    def clear_completed(self):
        self.data["tasks"] = [t for t in self.data.get("tasks", []) if not t.get("completed")]
        self.save_data()
        self.refresh_tasks()


def main():
    app = QApplication(sys.argv)
    window = ScheduleOverlay()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
