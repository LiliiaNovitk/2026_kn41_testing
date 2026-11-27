import pytest

from lab2.grades import GradeBook


# fixture з conftest.py доступна в усіх файлах папки tests без імпорту
@pytest.fixture
def grade_book():
    book = GradeBook()
    book.add_grade("Лілія", 95)
    book.add_grade("Лілія", 85)
    book.add_grade("Віктор", 70)
    return book
