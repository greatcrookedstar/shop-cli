__version__ = "1.0.0"

from .analyzers import ShoppingCart
from .pipeline import CheckoutPipeline
from .logger import setup_logging

__all__ = ["ShoppingCart", "CheckoutPipeline", "setup_logging", "__version__"]