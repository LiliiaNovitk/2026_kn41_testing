import pytest

from lab2.grades import validate_score, calculate_average, letter_grade


@pytest.mark.parametrize("score", [0, 50, 99.5, 100])
def test_validate_score_ok(score):
    assert validate_score(score) is None


@pytest.mark.parametrize("score", [-1, 101, 1000])
def test_validate_score_out_of_range(score):
    with pytest.raises(ValueError):
        validate_score(score)


@pytest.mark.parametrize("score", ["90", None, True])
def test_validate_score_wrong_type(score):
    with pytest.raises(TypeError):
        validate_score(score)


def test_calculate_average():
    assert calculate_average([90, 80, 70]) == 80
    assert calculate_average([1, 2]) == pytest.approx(1.5)


def test_calculate_average_empty():
    with pytest.raises(ValueError, match="Немає оцінок"):
        calculate_average([])


@pytest.mark.parametrize(
    ("score", "letter"),
    [(100, "A"), (90, "A"), (89, "B"), (75, "B"), (74, "C"), (60, "C"), (59, "F"), (0, "F")],
)
def test_letter_grade(score, letter):
    assert letter_grade(score) == letter


def test_grade_book_average(grade_book):
    assert grade_book.get_average("Лілія") == 90
    assert grade_book.get_letter_grade("Лілія") == "A"
    assert grade_book.get_letter_grade("Віктор") == "C"


def test_grade_book_students(grade_book):
    assert grade_book.students() == ["Віктор", "Лілія"]


def test_grade_book_unknown_student(grade_book):
    with pytest.raises(KeyError):
        grade_book.get_average("Марія")


def test_grade_book_empty_name(grade_book):
    with pytest.raises(ValueError):
        grade_book.add_grade("   ", 80)


def test_grade_book_save(grade_book, tmp_path):
    path = tmp_path / "grades.txt"
    grade_book.save(path)
    assert path.read_text(encoding="utf-8") == "Віктор;70.0\nЛілія;90.0"
