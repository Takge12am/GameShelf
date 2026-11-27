"""Точка входа в приложение GameShelf."""
import sys
from PyQt6.QtWidgets import QApplication
from db import Database
from main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("GameShelf")
    style_path = __import__("os").path.join(__import__("os").path.dirname(__file__), "styles.qss")
    if __import__("os").path.exists(style_path):
        with open(style_path, encoding="utf-8") as style_file:
            app.setStyleSheet(style_file.read())
    db = Database()
    db.initialize()
    window = MainWindow(db)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
