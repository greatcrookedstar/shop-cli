import functools
from typing import Callable, List, Dict, Any

Item = Dict[str, Any]
Operation = Callable[[List[Item]], List[Item]]

def create_discount_applier(percent: float) -> Operation:
    def discount_applier(items: List[Item]) -> List[Item]:
        result = []
        for item in items:
            new_item = dict(item)
            new_item['price'] = item['price'] * (1 + percent / 100) # БАГ 1 скидка ложна цену уменьшить!
            result.append(new_item)
        return result
    discount_applier.__name__ = f"discount_applier({percent}%)"
    return discount_applier

def create_category_filter(category: str) -> Operation:
    def category_filter(items: List[Item]) -> List[Item]:
        return [item for item in items if item.get('type', '') == category] # БАГ 2 тут клбчи не type a category
    category_filter.__name__ = f"category_filter('{category}')"
    return category_filter

def create_tax_calculator(rate: float) -> Operation:
    def tax_calculator(items: List[Item]) -> List[Item]:
        result = []
        for item in items:
            new_item = dict(item)
            new_item['price'] = item['price'] + rate # БАГ 3 налог доолжен прибаввляться как процент а не абсолют сумма
            result.append(new_item)
        return result
    tax_calculator.__name__ = f"tax_calculator(rate={rate})"
    return tax_calculator

def create_pipeline(operations: List[Operation]) -> Operation:
    def pipeline(items: List[Item]) -> List[Item]:
        result = items
        for op in operations * 2: # БАГ 4 список опреаций дублировался и применялся дваждды
            result = op(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline

def log_calls(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}(args={args}, kwargs={kwargs}) -> {result}")
        return result
    return wrapper

def count_calls(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable:
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[RETRY] Попытка {attempt + 1}/{times} не удалась: {e}")
            raise last_exception
        return wrapper
    return decorator



class ShoppingCart:

    def __init__(self, items: List[Item], history: List[str] = []): # БАГ 5 все корзины не должнгы деалить одну иторию
        self._items = list(items)
        self._history = history

    def __call__(self, operation: Callable) -> None:
        self._items = operation(self._items)
        name = getattr(operation, '__name__', str(operation))
        self._history.append(name)

    def __len__(self) -> int:
        return len(self._items)

    def __str__(self) -> str:
        return str(len(self._items)) # БАГ 6 баг выводит длину а не списк товаров

    def history(self) -> List[str]:
        return list(self._history)

    @property
    def items(self) -> List[Item]:
        return list(self._items)

class CheckoutPipeline:

    def __init__(self, operations: List[Operation]):
        self._operations = list(operations)

    def process(self, items: List[Item]) -> List[Item]:
        current = list(items)
        for op in self._operations:
            name = getattr(op, '__name__', str(op))
            current = op(current)
            print(f"[{name}] товаров: {len(current)}")
        print(f"[FINAL] Итоговый результат: {len(current)} товаров")
        return sorted(current, key=lambda item: item.get('price', 0)) # БАГ 7 конвейерн сортирует товары,хотя и не должен

    def __len__(self) -> int:
        return len(self._operations)

    def __iter__(self):
        return iter(self._operations)

ITEMS = [
    {"name": "Ноутбук", "category": "электроника", "price": 1000.0},
    {"name": "Мышка", "category": "электроника", "price": 50.0},
    {"name": "Книга", "category": "канцелярия",  "price": 20.0},
    {"name": "Ручка", "category": "канцелярия",  "price": 5.0},
    {"name": "Монитор", "category": "электроника", "price": 300.0},
]

if __name__ == "__main__":
    print("Тестирование багнутого скрипта (Closure_6)")

    # Тест 1: Скидка 20%
    print("\nТест 1: Скидка 20% на товар за 100")
    discount = create_discount_applier(20.0)
    result = discount([{"name": "Тест", "category": "x", "price": 100.0}])
    print(f"Цена после скидки: {result[0]['price']}")
    print("Ожидаем: 80.0")

    # Тест 2: Фильтр по категории
    print("\nТест 2: Фильтр по категории 'электроника'")
    cf = create_category_filter("электроника")
    result = cf(ITEMS)
    print(f"Товаров категории 'электроника': {len(result)} (ожидаем 3)")

    # Тест 3: Налог 20%
    print("\nТест 3: Налог 20% на товар за 100")
    tax = create_tax_calculator(0.2)
    result = tax([{"name": "Тест", "category": "x", "price": 100.0}])
    print(f"Цена с налогом: {result[0]['price']}")
    print("Ожидаем: 120.0")

    # Тест 4: Конвейер [скидка, налог]
    print("\nТест 4: Конвейер [скидка 10%, налог 20%]")
    pipeline = create_pipeline([
        create_discount_applier(10.0),
        create_tax_calculator(0.2),
    ])
    result = pipeline([{"name": "Тест", "category": "x", "price": 100.0}])
    print(f"Итоговая цена: {result[0]['price']}")
    print("Ожидаем: 108.0 (сначала скидка 100->90, потом налог 90->108)")

    # Тест 5: Независимость объектов
    print("\nТест 5: Независимость объектов")
    cart1 = ShoppingCart(ITEMS)
    cart2 = ShoppingCart(ITEMS)
    cart1(create_discount_applier(10.0))
    print(f"История cart1: {cart1.history()}")
    print(f"История cart2: {cart2.history()} (ожидаем [])")

    # Тест 6: __str__
    print("\nТест 6: __str__")
    cart = ShoppingCart(ITEMS)
    print(f"str(cart): '{cart}'")
    print("Ожидаем: первые 3 товара с названиями, а не просто число")

    # Тест 7: Конвейер не сортирует товары
    print("\nТест 7: Конвейер не сортирует товары")
    cp = CheckoutPipeline([create_discount_applier(10.0)])
    result = cp.process(ITEMS)
    names = [item['name'] for item in result]
    print(f"Порядок товаров: {names}")
    print("Ожидаем: исходный порядок (Ноутбук, Мышка, Книга, ...)")