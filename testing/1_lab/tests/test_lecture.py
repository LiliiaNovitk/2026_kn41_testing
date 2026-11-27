import unittest

from lab1.lecture import celsius_to_fahrenheit, Counter


class TestTemperature(unittest.TestCase):
    def test_with_assert(self):
        assert celsius_to_fahrenheit(0) == 32, "Має бути 32"
        assert celsius_to_fahrenheit(100) == 212, "Має бути 212"

    def test_with_unittest_methods(self):
        self.assertEqual(32, celsius_to_fahrenheit(0))
        self.assertEqual(-40, celsius_to_fahrenheit(-40))
        self.assertIsInstance(celsius_to_fahrenheit(36.6), float)
        self.assertAlmostEqual(97.88, celsius_to_fahrenheit(36.6), places=2)

    def test_with_subtest(self):
        cases = [(0, 32), (100, 212), (-40, -40), (36.6, 97.88)]
        for c, f in cases:
            with self.subTest(celsius=c):
                self.assertAlmostEqual(f, celsius_to_fahrenheit(c), places=2)


class TestCounter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.good_values = (0, 20, 10000)
        cls.bad_values = (-1, -10, -1000)

    def setUp(self):
        self.obj = Counter(5)

    def tearDown(self):
        del self.obj

    def test_increment(self):
        self.obj.increment()
        self.assertEqual(6, self.obj.get_value())

    def test_get_value(self):
        self.assertEqual(5, self.obj.get_value())
        self.assertIsInstance(self.obj.get_value(), int)

    def test_set_value(self):
        for v in self.good_values:
            with self.subTest(value=v):
                self.assertEqual(v, self.obj.set_value(v))

    def test_set_negative_value(self):
        for v in self.bad_values:
            with self.subTest(value=v):
                with self.assertRaises(ValueError):
                    self.obj.set_value(v)


if __name__ == "__main__":
    unittest.main(verbosity=2)
