from lab3.figure import Figure


def test_angles_without_assert():
    # такий тест збільшує coverage, але нічого не перевіряє
    for name in Figure.FIGURES:
        Figure(name, 1).get_angles


def test_angles_with_assert():
    assert Figure("квадрат", 1).get_angles == 4
    assert Figure("прямокутник", 1).get_angles == 4
    assert Figure("трикутник", 1).get_angles == 3
