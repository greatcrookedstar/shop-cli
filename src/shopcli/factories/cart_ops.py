from typing import Callable, List, Dict

def create_discount_applier(percent: float) -> Callable[[List[Dict]], List[Dict]]:
    def apply(items: List[Dict]) -> List[Dict]:
        return [{**item, 'price': round(item['price'] * (1 - percent / 100), 2)} for item in items]
    apply.custom_name = f"Скидка {percent}%"
    return apply

def create_category_filter(category: str) -> Callable[[List[Dict]], List[Dict]]:
    def filter_items(items: List[Dict]) -> List[Dict]:
        return [item for item in items if item['category'].lower() == category.lower()]
    filter_items.custom_name = f"Фильтр: {category}"
    return filter_items

def create_tax_calculator(rate: float) -> Callable[[List[Dict]], List[Dict]]:
    def apply_tax(items: List[Dict]) -> List[Dict]:
        return [{**item, 'price': round(item['price'] * (1 + rate), 2)} for item in items]
    apply_tax.custom_name = f"Налог {rate*100}%"
    return apply_tax

def create_pipeline(operations: List[Callable]) -> Callable:
    def process(items: List[Dict]) -> List[Dict]:
        result = items
        for op in operations:
            result = op(result)
        return result
    process.custom_name = "Конвейер операций"
    return process