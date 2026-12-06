import unittest
from shopcli.decorators import count_calls, retry

class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def foo(): pass
        foo()
        foo()
        self.assertEqual(foo.call_count, 2)

    def test_retry(self):
        attempts = 0
        @retry(times=3)
        def flaky():
            nonlocal attempts
            attempts += 1
            if attempts < 2: raise ValueError
            return "OK"
        self.assertEqual(flaky(), "OK")