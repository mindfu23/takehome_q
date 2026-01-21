"""
validate_dict_str_int.py

A decorator that ensures function arguments are of type dict[str, int].
Designed for Python 3.11+ monorepo environments to reduce duplicated validation logic.

Author: James Beach
Assessment for: Friendli.ai Technical Writer Position
"""

from functools import wraps
from typing import Callable, get_type_hints
import inspect


class DictValidationError(TypeError):
    """Raised when a dictionary argument fails type validation."""
    pass


def _is_valid_int(value) -> bool:
    """
    Check if a value is an integer but NOT a boolean.
    
    Why this matters: In Python, bool is a subclass of int, so
    isinstance(True, int) returns True. Most validation scenarios
    want to reject booleans as "whole numbers."
    """
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_dict(data, arg_name: str, func_name: str) -> None:
    """
    Validate that a single argument is dict[str, int].
    
    Args:
        data: The value to validate
        arg_name: Name of the argument (for error messages)
        func_name: Name of the function (for error messages)
    
    Raises:
        DictValidationError: If validation fails
    """
    # Step 1: Check it's a dictionary
    if not isinstance(data, dict):
        raise DictValidationError(
            f"In {func_name}(): argument '{arg_name}' must be a dict, "
            f"got {type(data).__name__}"
        )
    
    # Step 2: Check each key-value pair
    for key, value in data.items():
        # Keys must be strings
        if not isinstance(key, str):
            raise DictValidationError(
                f"In {func_name}(): argument '{arg_name}' must have string keys, "
                f"got key {repr(key)} of type {type(key).__name__}"
            )
        
        # Values must be integers (not booleans)
        if not _is_valid_int(value):
            raise DictValidationError(
                f"In {func_name}(): argument '{arg_name}' must have integer values, "
                f"got value {repr(value)} of type {type(value).__name__} for key '{key}'"
            )


def _is_dict_str_int_type(type_hint) -> bool:
    """
    Check if a type hint represents dict[str, int] or Dict[str, int].
    
    Handles both:
    - dict[str, int] (Python 3.9+ built-in generic)
    - Dict[str, int] (typing module)
    """
    # Handle None type hints
    if type_hint is None:
        return False
    
    # Get the origin (dict) and args (str, int) from the type hint
    origin = getattr(type_hint, '__origin__', None)
    args = getattr(type_hint, '__args__', ())
    
    # Check if it's dict[str, int] or Dict[str, int]
    if origin is dict and args == (str, int):
        return True
    
    return False


def validate_dict_str_int(func: Callable) -> Callable:
    """
    Decorator that validates arguments typed as dict[str, int].
    
    This decorator inspects the function's type hints and validates any
    argument that is annotated as dict[str, int]. It checks that:
    - The argument is actually a dictionary
    - All keys are strings
    - All values are integers (booleans are rejected)
    
    Arguments without dict[str, int] type hints pass through without validation.
    
    Example:
        @validate_dict_str_int
        def process_counts(data: dict[str, int]) -> int:
            return sum(data.values())
        
        process_counts({"apples": 3, "oranges": 5})  # Works: returns 8
        process_counts({"apples": "three"})          # Raises DictValidationError
        process_counts({"apples": True})             # Raises DictValidationError
        process_counts("not a dict")                 # Raises DictValidationError
    
    Args:
        func: The function to wrap
    
    Returns:
        The wrapped function with validation
    """
    # Get the function's type hints and signature once (not on every call)
    try:
        type_hints = get_type_hints(func)
    except Exception:
        # If we can't get type hints, fall back to no type-based validation
        type_hints = {}
    
    sig = inspect.signature(func)
    
    # Identify which parameters need validation (those typed as dict[str, int])
    params_to_validate = [
        name for name, hint in type_hints.items()
        if _is_dict_str_int_type(hint)
    ]
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Bind the arguments to parameter names
        try:
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
        except TypeError as e:
            # Let Python's normal argument binding errors through
            raise e
        
        # Validate each parameter that should be dict[str, int]
        for param_name in params_to_validate:
            if param_name in bound.arguments:
                value = bound.arguments[param_name]
                _validate_dict(value, param_name, func.__name__)
        
        # All validations passed—call the original function
        return func(*args, **kwargs)
    
    return wrapper


# ============================================================================
# DEMONSTRATION AND TESTING
# ============================================================================

if __name__ == "__main__":
    
    # Example 1: Basic usage
    @validate_dict_str_int
    def process_inventory(items: dict[str, int]) -> int:
        """Sum all item counts in inventory."""
        return sum(items.values())
    
    # Example 2: Multiple dict parameters
    @validate_dict_str_int
    def merge_counts(primary: dict[str, int], secondary: dict[str, int]) -> dict[str, int]:
        """Merge two count dictionaries."""
        result = dict(primary)
        for key, value in secondary.items():
            result[key] = result.get(key, 0) + value
        return result
    
    # Example 3: Mixed parameters (dict and non-dict)
    @validate_dict_str_int
    def apply_multiplier(data: dict[str, int], multiplier: int) -> dict[str, int]:
        """Multiply all values by a factor."""
        return {key: value * multiplier for key, value in data.items()}
    
    
    print("=" * 60)
    print("VALID INPUTS - These should all succeed")
    print("=" * 60)
    
    # Valid usage
    result1 = process_inventory({"apples": 10, "oranges": 5})
    print(f"✓ process_inventory: {result1}")
    
    result2 = merge_counts({"a": 1, "b": 2}, {"b": 3, "c": 4})
    print(f"✓ merge_counts: {result2}")
    
    result3 = apply_multiplier({"x": 2, "y": 3}, multiplier=10)
    print(f"✓ apply_multiplier: {result3}")
    
    
    print("\n" + "=" * 60)
    print("INVALID INPUTS - These should raise DictValidationError")
    print("=" * 60)
    
    test_cases = [
        ("String value instead of int", lambda: process_inventory({"apples": "ten"})),
        ("Boolean value (True)", lambda: process_inventory({"apples": True})),
        ("Float value", lambda: process_inventory({"apples": 3.14})),
        ("Integer key instead of string", lambda: process_inventory({1: 100})),
        ("Not a dict at all (list)", lambda: process_inventory([("a", 1)])),
        ("None value", lambda: process_inventory({"apples": None})),
        ("Not a dict at all (string)", lambda: process_inventory("not a dict")),
    ]
    
    for description, test_func in test_cases:
        try:
            test_func()
            print(f"✗ {description}: Should have raised an error!")
        except DictValidationError as e:
            print(f"✓ {description}")
            print(f"  Error: {e}")
        print()
    
    
    print("=" * 60)
    print("NON-DICT PARAMETERS - These should pass through unchanged")
    print("=" * 60)
    
    # The 'multiplier' parameter is int, not dict[str, int], so it's not validated
    result4 = apply_multiplier({"x": 5}, multiplier=3)
    print(f"✓ apply_multiplier with int param: {result4}")
    
    # Even if we pass something weird for a non-validated param, it passes through
    # (until the function itself fails)
    try:
        apply_multiplier({"x": 5}, multiplier="not an int")  # type: ignore
    except TypeError as e:
        print(f"✓ Non-dict param validation left to Python: {e}")
