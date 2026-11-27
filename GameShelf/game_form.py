"""Диалог добавления и редактирования игры."""
import os, shutil, uuid
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (QCheckBox, QDialog, QDoubleSpinBox, QFileDialog,
    QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QPushButton, QTextEdit, QVBoxLayout)
from db import get_base_dir

class GameForm(QDialog):
    def __init__(self, db, game_id=None, parent=None):
        super().__init__(parent)
        self.db, self.game_id = db, game_id
        self.poster, self.new_poster_source = None, None
        self.setWindowTitle("Добавить игру" if game_id is None else "Изменить игру")
        self.resize(620, 650)
        self.title_edit = QLineEdit()
        self.hours_spin = QDoubleSpinBox()
        self.hours_spin.setRange(0.5, 10000); self.hours_spin.setDecimals(1)
        self.hours_spin.setSuffix(" ч"); self.hours_spin.setValue(10)
        self.no_end = QCheckBox("Без конца / нет фиксированного времени")
        self.no_end.toggled.connect(lambda checked: self.hours_spin.setEnabled(not checked))
        hours_box = QHBoxLayout(); hours_box.addWidget(self.hours_spin); hours_box.addWidget(self.no_end)
        self.description = QTextEdit(); self.description.setFixedHeight(90)
        self.poster_label = QLabel("Постер не выбран")
        self.poster_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.poster_label.setFixedSize(140, 190)
        self.poster_label.setStyleSheet("border:1px solid #46536b;border-radius:8px")
        poster_btn = QPushButton("Выбрать изображение"); poster_btn.clicked.connect(self.choose_poster)
        poster_box = QHBoxLayout(); poster_box.addWidget(self.poster_label); poster_box.addWidget(poster_btn)
        form = QFormLayout()
        form.addRow("Название", self.title_edit); form.addRow("Время прохождения", hours_box)
        form.addRow("Описание", self.description); form.addRow("Постер", poster_box)
        self.genres = QListWidget(); self.platforms = QListWidget()
        for ident, name in db.get_genres(): self._add_item(self.genres, name, ident)
        for ident, name in db.get_platforms(): self._add_item(self.platforms, name, ident)
        lists = QHBoxLayout(); lists.addWidget(self._group("Жанры", self.genres)); lists.addWidget(self._group("Платформы", self.platforms))
        save = QPushButton("Сохранить"); save.clicked.connect(self.save)
        cancel = QPushButton("Отмена"); cancel.clicked.connect(self.reject)
        buttons = QHBoxLayout(); buttons.addStretch(); buttons.addWidget(save); buttons.addWidget(cancel)
        layout = QVBoxLayout(self); layout.addLayout(form); layout.addLayout(lists); layout.addLayout(buttons)
        if game_id is not None: self.load_game()

    def _group(self, title, widget):
        from PyQt6.QtWidgets import QGroupBox, QVBoxLayout
        box = QGroupBox(title); lay = QVBoxLayout(box); lay.addWidget(widget); return box

    @staticmethod
    def _add_item(widget, name, ident):
        item = QListWidgetItem(name); item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Unchecked); item.setData(Qt.ItemDataRole.UserRole, ident); widget.addItem(item)

    @staticmethod
    def _checked(widget):
        return [widget.item(i).data(Qt.ItemDataRole.UserRole) for i in range(widget.count())
                if widget.item(i).checkState() == Qt.CheckState.Checked]

    def _set_checked(self, widget, ids):
        for i in range(widget.count()):
            if widget.item(i).data(Qt.ItemDataRole.UserRole) in ids:
                widget.item(i).setCheckState(Qt.CheckState.Checked)

    def load_game(self):
        data = self.db.get_game(self.game_id)
        if not data: return
        title, hours, desc, poster = data
        self.title_edit.setText(title); self.description.setPlainText(desc or "")
        if hours is None: self.no_end.setChecked(True)
        else: self.hours_spin.setValue(hours)
        self.poster = poster
        if poster: self.show_poster(os.path.join(get_base_dir(), poster))
        genres, platforms = self.db.get_game_links(self.game_id)
        self._set_checked(self.genres, genres); self._set_checked(self.platforms, platforms)

    def choose_poster(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выбрать постер", "", "Изображения (*.png *.jpg *.jpeg *.webp)")
        if path:
            self.new_poster_source = path; self.show_poster(path)

    def show_poster(self, path):
        pix = QPixmap(path)
        if pix.isNull(): self.poster_label.setText("Постер не выбран"); self.poster_label.setPixmap(QPixmap())
        else: self.poster_label.setPixmap(pix.scaled(140, 190, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def save(self):
        title = self.title_edit.text().strip()
        genres, platforms = self._checked(self.genres), self._checked(self.platforms)
        if not title:
            QMessageBox.warning(self, "Проверка", "Введите название игры."); return
        if not genres or not platforms:
            QMessageBox.warning(self, "Проверка", "Выберите хотя бы один жанр и одну платформу."); return
        poster = self.poster
        if self.new_poster_source:
            folder = os.path.join(get_base_dir(), "posters"); os.makedirs(folder, exist_ok=True)
            ext = os.path.splitext(self.new_poster_source)[1].lower()
            name = uuid.uuid4().hex + ext
            shutil.copy2(self.new_poster_source, os.path.join(folder, name))
            poster = "posters/" + name
        hours = None if self.no_end.isChecked() else self.hours_spin.value()
        args = (title, hours, self.description.toPlainText().strip(), poster, genres, platforms)
        if self.game_id is None: self.db.add_game(*args)
        else: self.db.update_game(self.game_id, *args)
        self.accept()
