"""compact-json-for-llm: fewer prompt tokens from the JSON you already have."""

from .choose import POLICIES, Packed, Report, compare, expand, pack
from .tokens import make_counter
from .trim import Trim

__version__ = "0.1.0"
__all__ = ["POLICIES", "Packed", "Report", "Trim", "compare", "expand", "make_counter", "pack"]
