import unittest

from lab3.figure import Figure


class TestFigure(unittest.TestCase):
    def test_square_has_four_angles(self):
        self.assertEqual(4, Figure("квадрат", 1).get_angles)

    def test_rectangle_has_four_angles(self):
        self.assertEqual(4, Figure("прямокутник", 1).get_angles)

    def test_triangle_has_three_angles(self):
        self.assertEqual(3, Figure("трикутник", 1).get_angles)

    def test_invalid_length(self):
        with self.assertRaises(AssertionError):
            Figure("квадрат", 0)


if __name__ == "__main__":
    unittest.main()
