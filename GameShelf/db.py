"""Слой работы с SQLite для GameShelf."""
import os
import sqlite3
import sys

DB_NAME = "games.sqlite"


def get_base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


class Database:
    def __init__(self, path=None):
        self.path = path or os.path.join(get_base_dir(), DB_NAME)
        self.con = sqlite3.connect(self.path)
        self.con.execute("PRAGMA foreign_keys = ON")
        self.con.create_function("py_lower", 1, lambda value: value.lower() if value else value)

    def initialize(self):
        self.con.executescript("""
        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            hours REAL CHECK(hours IS NULL OR hours > 0),
            description TEXT DEFAULT '',
            poster TEXT
        );
        CREATE TABLE IF NOT EXISTS genres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS platforms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS game_genres (
            game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
            genre_id INTEGER NOT NULL REFERENCES genres(id) ON DELETE CASCADE,
            PRIMARY KEY(game_id, genre_id)
        );
        CREATE TABLE IF NOT EXISTS game_platforms (
            game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
            platform_id INTEGER NOT NULL REFERENCES platforms(id) ON DELETE CASCADE,
            PRIMARY KEY(game_id, platform_id)
        );
        """)
        self.con.commit()

    def get_games(self, search="", genre_id=None, platform_id=None):
        sql = """
        SELECT g.id, g.title, g.hours,
          (SELECT GROUP_CONCAT(x.name, ', ') FROM game_genres j
           JOIN genres x ON x.id=j.genre_id WHERE j.game_id=g.id),
          (SELECT GROUP_CONCAT(x.name, ', ') FROM game_platforms j
           JOIN platforms x ON x.id=j.platform_id WHERE j.game_id=g.id)
        FROM games g WHERE py_lower(g.title) LIKE ?
        """
        params = [f"%{(search or '').lower()}%"]
        if genre_id is not None:
            sql += " AND EXISTS(SELECT 1 FROM game_genres j WHERE j.game_id=g.id AND j.genre_id=?)"
            params.append(genre_id)
        if platform_id is not None:
            sql += " AND EXISTS(SELECT 1 FROM game_platforms j WHERE j.game_id=g.id AND j.platform_id=?)"
            params.append(platform_id)
        return self.con.execute(sql + " ORDER BY g.title COLLATE NOCASE", params).fetchall()

    def get_game(self, game_id):
        return self.con.execute(
            "SELECT title, hours, description, poster FROM games WHERE id=?", (game_id,)
        ).fetchone()

    def get_game_links(self, game_id):
        genres = [r[0] for r in self.con.execute("SELECT genre_id FROM game_genres WHERE game_id=?", (game_id,))]
        platforms = [r[0] for r in self.con.execute("SELECT platform_id FROM game_platforms WHERE game_id=?", (game_id,))]
        return genres, platforms

    def get_genres(self):
        return self.con.execute("SELECT id,name FROM genres ORDER BY name COLLATE NOCASE").fetchall()

    def get_platforms(self):
        return self.con.execute("SELECT id,name FROM platforms ORDER BY name COLLATE NOCASE").fetchall()

    def _replace_links(self, game_id, genre_ids, platform_ids):
        self.con.execute("DELETE FROM game_genres WHERE game_id=?", (game_id,))
        self.con.execute("DELETE FROM game_platforms WHERE game_id=?", (game_id,))
        self.con.executemany("INSERT INTO game_genres VALUES (?,?)", [(game_id, x) for x in genre_ids])
        self.con.executemany("INSERT INTO game_platforms VALUES (?,?)", [(game_id, x) for x in platform_ids])

    def add_game(self, title, hours, description, poster, genre_ids, platform_ids):
        with self.con:
            cur = self.con.execute(
                "INSERT INTO games(title,hours,description,poster) VALUES (?,?,?,?)",
                (title, hours, description, poster))
            self._replace_links(cur.lastrowid, genre_ids, platform_ids)

    def update_game(self, game_id, title, hours, description, poster, genre_ids, platform_ids):
        with self.con:
            self.con.execute(
                "UPDATE games SET title=?,hours=?,description=?,poster=? WHERE id=?",
                (title, hours, description, poster, game_id))
            self._replace_links(game_id, genre_ids, platform_ids)

    def delete_game(self, game_id):
        with self.con:
            self.con.execute("DELETE FROM games WHERE id=?", (game_id,))

    def add_dictionary_item(self, table, name):
        if table not in ("genres", "platforms"):
            raise ValueError("Недопустимый справочник")
        with self.con:
            self.con.execute(f"INSERT INTO {table}(name) VALUES (?)", (name.strip(),))

    def delete_dictionary_item(self, table, item_id):
        if table not in ("genres", "platforms"):
            raise ValueError("Недопустимый справочник")
        with self.con:
            self.con.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))

    def get_stats(self):
        total = self.con.execute("SELECT COUNT(*) FROM games").fetchone()[0]
        finite, endless = self.con.execute(
            "SELECT SUM(hours IS NOT NULL), SUM(hours IS NULL) FROM games"
        ).fetchone()
        avg = self.con.execute("SELECT AVG(hours) FROM games WHERE hours IS NOT NULL").fetchone()[0]
        genres = self.con.execute("""
            SELECT ge.name, COUNT(j.game_id) FROM genres ge
            LEFT JOIN game_genres j ON j.genre_id=ge.id
            GROUP BY ge.id ORDER BY COUNT(j.game_id) DESC, ge.name
        """).fetchall()
        platforms = self.con.execute("""
            SELECT p.name, COUNT(j.game_id) FROM platforms p
            LEFT JOIN game_platforms j ON j.platform_id=p.id
            GROUP BY p.id ORDER BY COUNT(j.game_id) DESC, p.name
        """).fetchall()
        return {"total": total, "finite": finite or 0, "endless": endless or 0,
                "average": avg, "genres": genres, "platforms": platforms}

    def replace_all_from_rows(self, rows):
        """Импортирует список словарей; существующие игры не удаляются."""
        added = 0
        for row in rows:
            title = (row.get("title") or "").strip()
            if not title:
                continue
            hours_text = (row.get("hours") or "").strip()
            hours = None if not hours_text or hours_text.lower() in ("null", "без конца", "none") else float(hours_text.replace(",", "."))
            genre_names = [x.strip() for x in (row.get("genres") or "").split(";") if x.strip()]
            platform_names = [x.strip() for x in (row.get("platforms") or "").split(";") if x.strip()]
            with self.con:
                for name in genre_names:
                    self.con.execute("INSERT OR IGNORE INTO genres(name) VALUES (?)", (name,))
                for name in platform_names:
                    self.con.execute("INSERT OR IGNORE INTO platforms(name) VALUES (?)", (name,))
                cur = self.con.execute(
                    "INSERT INTO games(title,hours,description,poster) VALUES (?,?,?,?)",
                    (title, hours, row.get("description", ""), row.get("poster") or None))
                gid = cur.lastrowid
                for name in genre_names:
                    geid = self.con.execute("SELECT id FROM genres WHERE name=?", (name,)).fetchone()[0]
                    self.con.execute("INSERT INTO game_genres VALUES (?,?)", (gid, geid))
                for name in platform_names:
                    pid = self.con.execute("SELECT id FROM platforms WHERE name=?", (name,)).fetchone()[0]
                    self.con.execute("INSERT INTO game_platforms VALUES (?,?)", (gid, pid))
            added += 1
        return added

    def close(self):
        self.con.close()
