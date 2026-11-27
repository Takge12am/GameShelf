"""Окно статистики каталога."""
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextBrowser, QPushButton

class StatsDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent); self.setWindowTitle("Статистика GameShelf"); self.resize(560, 560)
        stats = db.get_stats()
        layout = QVBoxLayout(self)
        avg = "—" if stats["average"] is None else f'{stats["average"]:.1f} ч'
        layout.addWidget(QLabel(f'<h2>Всего игр: {stats["total"]}</h2><p>С ограниченным временем: {stats["finite"]}<br>Без фиксированного конца: {stats["endless"]}<br>Среднее время прохождения: {avg}</p>'))
        text = QTextBrowser()
        html = "<h3>Популярность жанров</h3><table width='100%'>"
        for name, count in stats["genres"]:
            if count: html += f"<tr><td>{name}</td><td align='right'>{count}</td></tr>"
        html += "</table><h3>Игры по платформам</h3><table width='100%'>"
        for name, count in stats["platforms"]:
            if count: html += f"<tr><td>{name}</td><td align='right'>{count}</td></tr>"
        text.setHtml(html + "</table>"); layout.addWidget(text)
        close = QPushButton("Закрыть"); close.clicked.connect(self.accept); layout.addWidget(close)
