from typing import List, Dict, Callable

class ShoppingCart:
    def __init__(self, items: List[Dict]):
        self._items = items
        self._history: List[str] = []

    def __call__(self, operation: Callable):
        self._items = operation(self._items)
        op_name = getattr(operation, 'custom_name', operation.__name__)
        self._history.append(op_name)

    def __len__(self) -> int:
        return len(self._items)

    def __str__(self) -> str:
        if not self._items:
            return "Корзина пуста"
        sample = self._items[:3]
        items_str = ", ".join([f"{i['name']} ({i['price']} руб.)" for i in sample])
        suffix = "..." if len(self._items) > 3 else ""
        return f"Корзина: {items_str}{suffix}"

    def history(self) -> List[str]:
        return self._history