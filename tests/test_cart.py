import unittest

from app.cart import total


class TotalTest(unittest.TestCase):
    def test_no_discount(self):
        self.assertEqual(total([{"price": 50, "qty": 2}]), 100)

    def test_percent_discount(self):
        self.assertEqual(total([{"price": 100, "qty": 2}], 10), 180)


if __name__ == "__main__":
    unittest.main()
