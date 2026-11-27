"""Импорт и экспорт каталога в CSV."""
import csv
from PyQt6.QtWidgets import QFileDialog, QMessageBox

FIELDS = ["title", "hours", "description", "genres", "platforms", "poster"]

def export_csv(parent, db):
    path, _ = QFileDialog.getSaveFileName(parent, "Экспорт CSV", "gameshelf.csv", "CSV (*.csv)")
    if not path: return
    if not path.lower().endswith(".csv"): path += ".csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, delimiter=";")
        writer.writeheader()
        for game_id, title, hours, genres, platforms in db.get_games():
            _, _, description, poster = db.get_game(game_id)
            writer.writerow({"title": title, "hours": "" if hours is None else hours,
                "description": description or "", "genres": (genres or "").replace(", ", ";"),
                "platforms": (platforms or "").replace(", ", ";"), "poster": poster or ""})
    QMessageBox.information(parent, "Готово", f"Экспортировано в файл:\n{path}")

def import_csv(parent, db):
    path, _ = QFileDialog.getOpenFileName(parent, "Импорт CSV", "", "CSV (*.csv)")
    if not path: return
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            sample = file.read(2048); file.seek(0)
            delimiter = ";" if sample.count(";") >= sample.count(",") else ","
            reader = csv.DictReader(file, delimiter=delimiter)
            required = {"title", "hours", "description", "genres", "platforms"}
            if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
                raise ValueError("В CSV должны быть столбцы: " + ", ".join(sorted(required)))
            count = db.replace_all_from_rows(reader)
        QMessageBox.information(parent, "Импорт завершён", f"Добавлено игр: {count}")
    except Exception as error:
        QMessageBox.critical(parent, "Ошибка импорта", str(error))
