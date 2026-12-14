import functools
from typing import Callable
import logging
logger = logging.getLogger("shopcli")

def log_calls(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug(f"[LOG] Вызов '{func.__name__}'...")
        result = func(*args, **kwargs)
        logger.debug(f"[LOG] Результат: {result}")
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
                    logger.debug(f"[RETRY] Попытка {attempt + 1} провалилась: {e}")
            raise last_exception
        return wrapper
    return decorator