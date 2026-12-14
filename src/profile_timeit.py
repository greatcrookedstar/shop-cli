import timeit
setup_code = """
from shopcli.factories import create_discount_applier
items = [{'price': 100.0} for _ in range(1000)]
f = create_discount_applier(10)
"""
stmt = "f(items)"
t = timeit.timeit(stmt, setup_code, number=100)
print(f"Время 100 вызовов фильтра на 1000 товаров: {t:.4f} сек")