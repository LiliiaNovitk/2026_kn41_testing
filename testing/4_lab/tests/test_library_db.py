import pytest

from lab4.library_db import LibraryDatabase


# для кожного тесту окрема база у тимчасовій папці
@pytest.fixture
def db(tmp_path):
    database = LibraryDatabase(str(tmp_path / "library_test.db"))
    yield database
    database.close()


@pytest.mark.parametrize("names", [["Дмитро", "Олена"], ["Богдан", "Марія", "Ірина", "Сергій"]])
def test_add_students(db, names):
    for name in names:
        db.add_student(name)
    # якби база була спільна, у другому наборі було б 6 студентів, а не 4
    assert db.list_students() == names


@pytest.fixture
def db_with_students(db):
    for name in ["Дмитро", "Олена", "Богдан"]:
        db.add_student(name)
    return db


def test_add_and_delete_student(db_with_students):
    db = db_with_students
    # 1. у базі 3 студенти
    assert len(db.list_students()) == 3

    # 2. додаємо нового
    new_id = db.add_student("Лілія")
    assert len(db.list_students()) == 4
    assert db.get_student(new_id) == "Лілія"

    # 3. видаляємо
    db.delete_student(new_id)
    assert len(db.list_students()) == 3

    # 4. студента з таким id більше немає
    assert db.get_student(new_id) is None


def test_data_saved_in_file(tmp_path):
    path = str(tmp_path / "library_test.db")
    first = LibraryDatabase(path)
    first.add_student("Лілія")
    first.close()

    # нове з'єднання з тим самим файлом бачить дані
    second = LibraryDatabase(path)
    assert second.list_students() == ["Лілія"]
    second.close()
