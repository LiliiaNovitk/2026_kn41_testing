import pytest

from lab2.figure import Figure


@pytest.fixture
def length():
    return 10


@pytest.fixture
def square(length):
    return Figure("квадрат", length)


@pytest.mark.unit
def test_triangle_type():
    assert Figure("трикутник", 4).type == "трикутник"


@pytest.mark.unit
def test_square_length(square):
    assert square.get_figure_length == 10


def test_square_properties(square):
    assert square.type == "квадрат"
    assert square.get_angles == 4


@pytest.mark.parametrize("figure_type", Figure.FIGURES)
def test_allowed_figure(figure_type):
    assert Figure(figure_type, 1).type == figure_type


@pytest.mark.parametrize(
    ("figure_type", "angles"),
    [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)],
)
def test_angles(figure_type, angles):
    assert Figure(figure_type, 5).get_angles == angles


@pytest.mark.parametrize("figure_type", ["коло", "ромб", "Квадрат", "", " квадрат"])
def test_invalid_figure(figure_type):
    with pytest.raises(AssertionError, match="Невідомий тип фігури"):
        Figure(figure_type, 1)


@pytest.mark.parametrize("length", [0, -1, -100])
def test_invalid_length(length):
    with pytest.raises(AssertionError, match="Довжина"):
        Figure("квадрат", length)
