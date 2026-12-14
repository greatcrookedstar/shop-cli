from typing import List, Dict, Callable
import logging
logger = logging.getLogger("shopcli")
class CheckoutPipeline:
    def __init__(self, operations: List[Callable]):
        self._operations = operations

    def process(self, items: List[Dict]) -> List[Dict]:
        current_items = items
        for op in self._operations:
            op_name = getattr(op, 'custom_name', op.__name__)
            logger.debug(f"Шаг конвейера: {op_name} ")
            current_items = op(current_items)
        return current_items

    def __len__(self) -> int:
        return len(self._operations)

    def __iter__(self):
        return iter(self._operations)