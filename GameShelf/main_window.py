"""Главное окно GameShelf."""
import os
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QLabel,
    QTextBrowser, QPushButton, QMessageBox, QAbstractItemView, QToolBar, QFileDialog)
from db import get_base_dir
from game_form import GameForm
from dictionaries import DictionariesDialog
from stats_window import StatsDialog
from csv_tools import export_csv, import_csv

def format_hours(value):
    return "Без конца" if value is None else f"{value:g} ч"

class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__(); self.db = db; self.setWindowTitle("GameShelf — каталог игр"); self.resize(1200, 720)
        self._build_ui(); self.load_filters(); self.load_games()

    def _build_ui(self):
        toolbar = QToolBar("Главное меню"); toolbar.setMovable(False); self.addToolBar(toolbar)
        actions = [
            ("＋ Добавить", self.add_game), ("✎ Изменить", self.edit_game),
            ("✕ Удалить", self.delete_game), ("Справочники", self.open_dictionaries),
            ("Статистика", self.open_stats), ("Импорт CSV", lambda: self.csv_action(True)),
            ("Экспорт CSV", lambda: self.csv_action(False)),
        ]
        for label, callback in actions:
            button = QPushButton(label); button.clicked.connect(callback); toolbar.addWidget(button)

        self.search = QLineEdit(); self.search.setPlaceholderText("Поиск по названию игры…")
        self.search.textChanged.connect(self.load_games)
        self.genre = QComboBox(); self.genre.currentIndexChanged.connect(self.load_games)
        self.platform = QComboBox(); self.platform.currentIndexChanged.connect(self.load_games)
        filters = QHBoxLayout(); filters.addWidget(self.search, 3); filters.addWidget(self.genre); filters.addWidget(self.platform)
        self.table = QTableWidget(0, 5); self.table.setHorizontalHeaderLabels(["ID", "Название", "Часы", "Жанры", "Платформы"])
        self.table.setColumnHidden(0, True); self.table.verticalHeader().hide()
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.itemSelectionChanged.connect(self.show_details)
        self.poster = QLabel("Выберите игру"); self.poster.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.poster.setMinimumSize(230, 300); self.poster.setMaximumWidth(280)
        self.poster.setStyleSheet("border:1px solid #34425a;border-radius:12px;padding:8px")
        self.detail_title = QLabel("Информация об игре"); self.detail_title.setObjectName("detailTitle")
        self.detail_hours = QLabel("")
        self.description = QTextBrowser(); self.description.setOpenExternalLinks(True)
        right = QVBoxLayout(); right.addWidget(self.poster, 2, Qt.AlignmentFlag.AlignHCenter)
        right.addWidget(self.detail_title); right.addWidget(self.detail_hours); right.addWidget(self.description, 1)
        content = QHBoxLayout(); left = QVBoxLayout(); left.addLayout(filters); left.addWidget(self.table, 1)
        content.addLayout(left, 3); content.addLayout(right, 1)
        central = QWidget(); layout = QVBoxLayout(central); layout.addLayout(content); self.setCentralWidget(central)
        self.statusBar().showMessage("Готово")

    def load_filters(self):
        self.genre.blockSignals(True); self.platform.blockSignals(True)
        self.genre.clear(); self.platform.clear()
        self.genre.addItem("Все жанры", None); self.platform.addItem("Все платформы", None)
        for ident, name in self.db.get_genres(): self.genre.addItem(name, ident)
        for ident, name in self.db.get_platforms(): self.platform.addItem(name, ident)
        self.genre.blockSignals(False); self.platform.blockSignals(False)

    def load_games(self, *_):
        games = self.db.get_games(self.search.text().strip(), self.genre.currentData(), self.platform.currentData())
        self.table.setRowCount(len(games))
        for row, game in enumerate(games):
            values = [game[0], game[1], format_hours(game[2]), game[3] or "—", game[4] or "—"]
            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))
        self.statusBar().showMessage(f"Найдено игр: {len(games)}")

    def selected_id(self):
        row = self.table.currentRow()
        if row < 0: return None
        return int(self.table.item(row, 0).text())

    def show_details(self):
        ident = self.selected_id()
        if ident is None: return
        data = self.db.get_game(ident)
        if not data: return
        title, hours, desc, poster = data
        self.detail_title.setText(title); self.detail_hours.setText("Время прохождения: " + format_hours(hours))
        self.description.setPlainText(desc or "")
        pix = QPixmap(os.path.join(get_base_dir(), poster)) if poster else QPixmap()
        if pix.isNull(): self.poster.setPixmap(QPixmap()); self.poster.setText("Постер отсутствует")
        else: self.poster.setText(""); self.poster.setPixmap(pix.scaled(240, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def add_game(self):
        if GameForm(self.db, parent=self).exec(): self.load_filters(); self.load_games()

    def edit_game(self):
        ident = self.selected_id()
        if ident is None: QMessageBox.information(self, "Выбор игры", "Сначала выберите игру в таблице."); return
        if GameForm(self.db, ident, self).exec(): self.load_filters(); self.load_games(); self.show_details()

    def delete_game(self):
        ident = self.selected_id()
        if ident is None: QMessageBox.information(self, "Выбор игры", "Сначала выберите игру."); return
        title = self.db.get_game(ident)[0]
        if QMessageBox.question(self, "Удаление", f"Удалить игру «{title}»?") == QMessageBox.StandardButton.Yes:
            self.db.delete_game(ident); self.load_games()
            self.poster.setPixmap(QPixmap()); self.poster.setText("Выберите игру")
            self.detail_title.setText("Информация об игре"); self.detail_hours.clear(); self.description.clear()

    def open_dictionaries(self):
        DictionariesDialog(self.db, self).exec(); self.load_filters(); self.load_games()

    def open_stats(self): StatsDialog(self.db, self).exec()

    def csv_action(self, importing):
        if importing: import_csv(self, self.db)
        else: export_csv(self, self.db)
        self.load_filters(); self.load_games()

    def closeEvent(self, event):
        self.db.close(); event.accept()
