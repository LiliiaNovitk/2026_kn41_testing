import unittest

from lab1.figure import Figure


class TestFigure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        print("\n=== setUpClass: починаємо тести Figure ===")
        cls.angles = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}

    @classmethod
    def tearDownClass(cls):
        print("=== tearDownClass: тести Figure завершено ===")
        del cls.angles

    def setUp(self):
        self.obj = Figure("квадрат", 5)

    def tearDown(self):
        del self.obj

    def test_figure_type(self):
        self.assertEqual("квадрат", self.obj.get_figure_type)

    def test_figure_length(self):
        self.assertEqual(5, self.obj.get_figure_length)

    def test_angles(self):
        self.assertEqual(4, Figure("квадрат", 2).get_angles)
        self.assertEqual(4, Figure("прямокутник", 3).get_angles)
        self.assertEqual(3, Figure("трикутник", 4).get_angles)

    def test_all_figures_subtest(self):
        for figure_type in Figure.FIGURES:
            with self.subTest(figure_type=figure_type):
                f = Figure(figure_type, 10)
                self.assertEqual(figure_type, f.get_figure_type)
                self.assertEqual(10, f.get_figure_length)
                self.assertEqual(self.angles[figure_type], f.get_angles)

    def test_figure_lengths(self):
        for length in [1, 5, 10]:
            with self.subTest(length=length):
                self.assertEqual(length, Figure("квадрат", length).get_figure_length)

    def test_zero_length(self):
        with self.assertRaises(AssertionError):
            Figure("квадрат", 0)

    def test_negative_length(self):
        for length in [-1, -10]:
            with self.subTest(length=length):
                with self.assertRaises(AssertionError):
                    Figure("трикутник", length)

    def test_unknown_figure(self):
        for figure_type in ["коло", "ромб", ""]:
            with self.subTest(figure_type=figure_type):
                with self.assertRaises(AssertionError):
                    Figure(figure_type, 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
