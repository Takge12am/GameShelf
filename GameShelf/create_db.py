"""Создание структуры БД и заполнение стартовыми данными."""
from db import Database

PLATFORMS = ["PC", "PlayStation 5", "PlayStation 4", "Xbox Series X|S",
             "Nintendo Switch", "Android", "iOS"]
GENRES = ["Экшен", "RPG", "Приключения", "Головоломка", "Стратегия",
          "Песочница", "Платформер", "Шутер", "Симулятор"]
GAMES = [
    ("The Witcher 3", 51, "Открытый мир, охота на монстров и судьба Цири.", ["RPG", "Приключения"], ["PC", "PlayStation 5", "PlayStation 4", "Xbox Series X|S", "Nintendo Switch"]),
    ("Portal 2", 8, "Головоломки с порталами и язвительный ИИ.", ["Головоломка", "Приключения"], ["PC"]),
    ("Minecraft", None, "Песочница: строй, добывай, выживай.", ["Песочница", "Приключения"], ["PC", "PlayStation 5", "PlayStation 4", "Xbox Series X|S", "Nintendo Switch", "Android", "iOS"]),
    ("Stardew Valley", 53, "Фермерский симулятор: ферма, дружба с жителями и шахты.", ["Симулятор", "RPG"], ["PC", "PlayStation 4", "Nintendo Switch", "Android", "iOS"]),
    ("Hollow Knight", 27, "Мрачный платформер в подземном королевстве насекомых.", ["Платформер", "Экшен", "Приключения"], ["PC", "PlayStation 4", "Xbox Series X|S", "Nintendo Switch"]),
    ("Celeste", 8, "Сложный платформер о восхождении на гору.", ["Платформер"], ["PC", "PlayStation 4", "Xbox Series X|S", "Nintendo Switch"]),
    ("Terraria", None, "2D-песочница с копанием, крафтом и боссами.", ["Песочница", "Экшен", "Приключения"], ["PC", "PlayStation 4", "Xbox Series X|S", "Nintendo Switch", "Android", "iOS"]),
    ("Doom Eternal", 13, "Быстрый шутер от первого лица про истребление демонов.", ["Шутер", "Экшен"], ["PC", "PlayStation 4", "Xbox Series X|S", "Nintendo Switch"]),
]

def main():
    db = Database()
    db.initialize()
    if not db.get_games():
        for name in GENRES:
            db.add_dictionary_item("genres", name)
        for name in PLATFORMS:
            db.add_dictionary_item("platforms", name)
        genre_map = dict((name, ident) for ident, name in db.get_genres())
        platform_map = dict((name, ident) for ident, name in db.get_platforms())
        for title, hours, desc, genres, platforms in GAMES:
            db.add_game(title, hours, desc, None,
                        [genre_map[x] for x in genres],
                        [platform_map[x] for x in platforms])
    print("База готова:", db.path)
    print("Игр:", len(db.get_games()))
    db.close()

if __name__ == "__main__":
    main()
