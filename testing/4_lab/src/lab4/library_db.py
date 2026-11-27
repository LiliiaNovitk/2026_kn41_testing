import sqlite3


class LibraryDatabase:
    def __init__(self, db_name: str = "library.db") -> None:
        self.connection = sqlite3.connect(db_name)
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS students "
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)"
        )
        self.connection.commit()

    def add_student(self, name: str) -> int:
        cursor = self.connection.execute("INSERT INTO students (name) VALUES (?)", (name,))
        self.connection.commit()
        return cursor.lastrowid

    def delete_student(self, student_id: int) -> None:
        self.connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
        self.connection.commit()

    def get_student(self, student_id: int) -> str | None:
        row = self.connection.execute(
            "SELECT name FROM students WHERE id = ?", (student_id,)
        ).fetchone()
        return row[0] if row else None

    def list_students(self) -> list[str]:
        rows = self.connection.execute("SELECT name FROM students ORDER BY id").fetchall()
        return [row[0] for row in rows]

    def close(self) -> None:
        self.connection.close()
