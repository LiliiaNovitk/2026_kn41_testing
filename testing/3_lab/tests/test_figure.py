import pytest

from lab3.figure import Figure, main


def test_triangle_angles():
    assert Figure("трикутник", 1).get_angles == 3


@pytest.mark.parametrize(("figure_type", "angles"), [("квадрат", 4), ("прямокутник", 4)])
def test_four_angles(figure_type, angles):
    assert Figure(figure_type, 1).get_angles == angles


def test_unknown_type_uses_fallback():
    figure = Figure("квадрат", 1)
    figure.type = "коло"
    assert figure.get_angles == 0


@pytest.mark.parametrize(
    ("figure_type", "length", "perimeter"),
    [("квадрат", 5, 20), ("прямокутник", 2, 8), ("трикутник", 3, 9)],
)
def test_perimeter(figure_type, length, perimeter):
    assert Figure(figure_type, length).perimeter() == perimeter


def test_invalid_length():
    with pytest.raises(AssertionError):
        Figure("квадрат", 0)


def test_invalid_type():
    with pytest.raises(AssertionError):
        Figure("коло", 1)


def test_main(capsys):
    main()
    out = capsys.readouterr().out
    assert "трикутник 3 6" in out
