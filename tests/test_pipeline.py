import unittest
from shopcli.pipeline import CheckoutPipeline


class TestPipeline(unittest.TestCase):
    def test_process(self):
        def add_ten(items): return [{'name': i['name'], 'price': i['price'] + 10} for i in items]

        add_ten.custom_name = "add_ten"

        pipeline = CheckoutPipeline([add_ten])
        res = pipeline.process([{'name': 'A', 'price': 100}])
        self.assertEqual(res[0]['price'], 110)