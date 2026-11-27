GAMESHELF — инструкция по запуску

1. Установи Python 3.10 или новее.
2. Распакуй папку GameShelf.
3. Открой терминал в папке проекта.
4. Установи зависимости:
   pip install -r requirements.txt
5. Запусти:
   python main.py

Если базы games.sqlite ещё нет или она пустая, создай и заполни её:
   python create_db.py

Возможности:
- просмотр игр, поиск и фильтрация по жанру и платформе;
- добавление, редактирование и удаление игр;
- выбор постера;
- управление жанрами и платформами;
- статистика;
- импорт и экспорт CSV.

Формат CSV:
title;hours;description;genres;platforms;poster
Несколько жанров или платформ в ячейке разделяются точкой с запятой.
Пустое поле hours означает «без конца».

Важно: импорт добавляет игры в текущую базу, не удаляя существующие записи.




# GameShelf

GameShelf is a desktop application for managing a video game collection.

## Features
- Add, edit and delete games
- Search and filter games by genre and platform
- Manage genres and platforms
- Store game posters
- View collection statistics
- Import and export game data using CSV
- SQLite database
- Custom dark interface

## Technologies
- Python
- PyQt6
- SQLite
- CSV

## Installation

1. Clone the repository:
   ```bash
   git clone YOUR_REPOSITORY_URL
   ```
2. Open the project folder:
   ```bash
   cd GameShelf
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python main.py
   ```

## Author
Created as an educational project.