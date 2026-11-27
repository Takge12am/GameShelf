"""Окно управления жанрами и платформами."""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
    QWidget, QListWidget, QLineEdit, QPushButton, QMessageBox)

class DictionariesDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent); self.db = db
        self.setWindowTitle("Справочники"); self.resize(500, 420)
        self.tabs = QTabWidget(); self.widgets = {}
        layout = QVBoxLayout(self); layout.addWidget(self.tabs)
        for table, title, getter in (("genres", "Жанры", db.get_genres), ("platforms", "Платформы", db.get_platforms)):
            page = QWidget(); box = QVBoxLayout(page); listing = QListWidget()
            self.widgets[table] = listing
            line = QLineEdit(); line.setPlaceholderText("Название нового элемента")
            add = QPushButton("Добавить"); delete = QPushButton("Удалить выбранное")
            row = QHBoxLayout(); row.addWidget(line); row.addWidget(add)
            box.addWidget(listing); box.addLayout(row); box.addWidget(delete)
            add.clicked.connect(lambda _, t=table, l=line: self.add_item(t, l))
            delete.clicked.connect(lambda _, t=table: self.delete_item(t))
            self.tabs.addTab(page, title); self.refresh(table)
        close = QPushButton("Закрыть"); close.clicked.connect(self.accept); layout.addWidget(close)

    def refresh(self, table):
        widget = self.widgets[table]; widget.clear()
        rows = self.db.get_genres() if table == "genres" else self.db.get_platforms()
        for ident, name in rows:
            from PyQt6.QtWidgets import QListWidgetItem
            item = QListWidgetItem(name); item.setData(32, ident); widget.addItem(item)

    def add_item(self, table, line):
        name = line.text().strip()
        if not name: return
        try: self.db.add_dictionary_item(table, name); line.clear(); self.refresh(table)
        except Exception as error: QMessageBox.warning(self, "Не удалось добавить", str(error))

    def delete_item(self, table):
        item = self.widgets[table].currentItem()
        if not item: return
        answer = QMessageBox.question(self, "Удаление", f"Удалить «{item.text()}»? Связи с играми тоже будут удалены.")
        if answer == QMessageBox.StandardButton.Yes:
            self.db.delete_dictionary_item(table, item.data(32)); self.refresh(table)
