import unittest
from shopcli.factories import create_discount_applier, create_category_filter

class TestFactories(unittest.TestCase):
    def test_discount(self):
        items = [{'name': 'A', 'category': 'X', 'price': 100}]
        f = create_discount_applier(10)
        res = f(items)
        self.assertEqual(res[0]['price'], 90.0)

    def test_filter(self):
        items = [{'name': 'A', 'category': 'X', 'price': 100}, {'name': 'B', 'category': 'Y', 'price': 50}]
        f = create_category_filter('X')
        res = f(items)
        self.assertEqual(len(res), 1)