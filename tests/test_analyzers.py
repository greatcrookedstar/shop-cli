import unittest
from shopcli.analyzers import ShoppingCart

class TestAnalyzer(unittest.TestCase):
    def test_call_and_history(self):
        cart = ShoppingCart([{'name': 'A', 'price': 100}])
        def dummy_op(items): return items
        dummy_op.custom_name = "TestOp"
        cart(dummy_op)
        self.assertEqual(cart.history(), ["TestOp"])