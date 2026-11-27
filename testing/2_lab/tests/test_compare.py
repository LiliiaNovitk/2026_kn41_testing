import unittest

import pytest

from lab2.figure import Figure


# той самий тест у стилі unittest
class TestFigureUnittest(unittest.TestCase):
    def setUp(self):
        self.square = Figure("квадрат", 10)

    def test_length(self):
        self.assertEqual(10, self.square.get_figure_length)

    def test_invalid(self):
        with self.assertRaises(AssertionError):
            Figure("коло", 1)


# і у стилі pytest
@pytest.fixture
def square():
    return Figure("квадрат", 10)


def test_length(square):
    assert square.get_figure_length == 10


def test_invalid():
    with pytest.raises(AssertionError):
        Figure("коло", 1)
