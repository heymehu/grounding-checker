"""Check how well an answer is grounded in a reference document."""

from .checker import Result, check, missing_facts
from .extract import Fact, extract_facts

__all__ = ["Fact", "Result", "check", "extract_facts", "missing_facts"]
