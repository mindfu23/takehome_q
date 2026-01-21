"""
Test suite for validate_dict_str_int decorator.

Run with: pytest test_validate_dict_str_int.py -v
"""

import pytest
from validate_dict_str_int import validate_dict_str_int, DictValidationError


# ============================================================================
# Test fixture: A simple decorated function
# ============================================================================

@validate_dict_str_int
def sample_function(data: dict[str, int]) -> int:
    """Sample function that sums dictionary values."""
    return sum(data.values())


@validate_dict_str_int
def multi_dict_function(a: dict[str, int], b: dict[str, int]) -> dict[str, int]:
    """Function accepting multiple dictionaries."""
    result = dict(a)
    result.update(b)
    return result


@validate_dict_str_int
def mixed_params(data: dict[str, int], multiplier: int, name: str = "default") -> int:
    """Function with dict and non-dict parameters."""
    return sum(data.values()) * multiplier


@validate_dict_str_int
def untyped_function(data):
    """Function without type hints - should not be validated."""
    return data


# ============================================================================
# Tests for VALID inputs
# ============================================================================

class TestValidInputs:
    """Tests that should pass without raising exceptions."""
    
    def test_simple_dict(self):
        """Basic valid dictionary."""
        assert sample_function({"a": 1, "b": 2}) == 3
    
    def test_empty_dict(self):
        """Empty dictionary is valid."""
        assert sample_function({}) == 0
    
    def test_negative_integers(self):
        """Negative integers are valid."""
        assert sample_function({"a": -5, "b": 10}) == 5
    
    def test_zero_values(self):
        """Zero is a valid integer."""
        assert sample_function({"a": 0, "b": 0}) == 0
    
    def test_large_integers(self):
        """Large integers are valid."""
        assert sample_function({"big": 10**100}) == 10**100
    
    def test_multiple_dicts(self):
        """Multiple dict parameters all validated."""
        result = multi_dict_function({"a": 1}, {"b": 2})
        assert result == {"a": 1, "b": 2}
    
    def test_mixed_params_valid(self):
        """Non-dict parameters pass through without validation."""
        assert mixed_params({"x": 5}, 2, name="test") == 10
    
    def test_keyword_arguments(self):
        """Works with keyword arguments."""
        assert sample_function(data={"a": 1, "b": 2}) == 3


# ============================================================================
# Tests for INVALID inputs
# ============================================================================

class TestInvalidInputs:
    """Tests that should raise DictValidationError."""
    
    def test_string_value(self):
        """String values should be rejected."""
        with pytest.raises(DictValidationError, match="integer values"):
            sample_function({"a": "not an int"})
    
    def test_boolean_true(self):
        """Boolean True should be rejected (not treated as 1)."""
        with pytest.raises(DictValidationError, match="integer values"):
            sample_function({"a": True})
    
    def test_boolean_false(self):
        """Boolean False should be rejected (not treated as 0)."""
        with pytest.raises(DictValidationError, match="integer values"):
            sample_function({"a": False})
    
    def test_float_value(self):
        """Float values should be rejected."""
        with pytest.raises(DictValidationError, match="integer values"):
            sample_function({"a": 3.14})
    
    def test_none_value(self):
        """None values should be rejected."""
        with pytest.raises(DictValidationError, match="integer values"):
            sample_function({"a": None})
    
    def test_integer_key(self):
        """Integer keys should be rejected."""
        with pytest.raises(DictValidationError, match="string keys"):
            sample_function({1: 100})
    
    def test_tuple_key(self):
        """Tuple keys should be rejected."""
        with pytest.raises(DictValidationError, match="string keys"):
            sample_function({("a", "b"): 100})
    
    def test_not_a_dict_list(self):
        """List should be rejected."""
        with pytest.raises(DictValidationError, match="must be a dict"):
            sample_function([("a", 1)])
    
    def test_not_a_dict_string(self):
        """String should be rejected."""
        with pytest.raises(DictValidationError, match="must be a dict"):
            sample_function("not a dict")
    
    def test_not_a_dict_none(self):
        """None should be rejected."""
        with pytest.raises(DictValidationError, match="must be a dict"):
            sample_function(None)
    
    def test_nested_dict_not_validated(self):
        """Nested dicts have their parent validated but inner dict is just an object."""
        # This should fail because the value is a dict, not an int
        with pytest.raises(DictValidationError, match="integer values"):
            sample_function({"a": {"nested": 1}})
    
    def test_second_dict_invalid(self):
        """When multiple dicts, all are validated."""
        with pytest.raises(DictValidationError):
            multi_dict_function({"a": 1}, {"b": "invalid"})


# ============================================================================
# Tests for error message quality
# ============================================================================

class TestErrorMessages:
    """Verify error messages are helpful."""
    
    def test_error_includes_function_name(self):
        """Error message should include the function name."""
        with pytest.raises(DictValidationError) as exc_info:
            sample_function({"a": "bad"})
        assert "sample_function" in str(exc_info.value)
    
    def test_error_includes_argument_name(self):
        """Error message should include the argument name."""
        with pytest.raises(DictValidationError) as exc_info:
            sample_function({"a": "bad"})
        assert "data" in str(exc_info.value)
    
    def test_error_includes_bad_key(self):
        """Error message should include the problematic key."""
        with pytest.raises(DictValidationError) as exc_info:
            sample_function({"good": 1, "bad_key": "oops"})
        assert "bad_key" in str(exc_info.value)
    
    def test_error_includes_actual_type(self):
        """Error message should include the actual type received."""
        with pytest.raises(DictValidationError) as exc_info:
            sample_function({"a": 3.14})
        assert "float" in str(exc_info.value)


# ============================================================================
# Tests for type-hint-based validation
# ============================================================================

class TestTypeHintBehavior:
    """Test that the decorator respects type hints."""
    
    def test_untyped_function_not_validated(self):
        """Functions without dict[str, int] hints should not be validated."""
        # This would fail if we validated all dicts regardless of type hints
        result = untyped_function({"a": "string value"})
        assert result == {"a": "string value"}
    
    def test_only_dict_str_int_params_validated(self):
        """Only parameters typed as dict[str, int] are validated."""
        # The 'multiplier' param is int, not dict[str, int], so it passes through
        # This test verifies that only dict[str, int] typed params trigger validation
        # A non-dict param with wrong type will cause a Python error, not our validator
        result = mixed_params({"x": 5}, 2)  # Valid: our validator doesn't check multiplier
        assert result == 10


# ============================================================================
# Tests for decorator behavior
# ============================================================================

class TestDecoratorBehavior:
    """Test that the decorator preserves function metadata."""
    
    def test_preserves_function_name(self):
        """Decorator should preserve __name__."""
        assert sample_function.__name__ == "sample_function"
    
    def test_preserves_docstring(self):
        """Decorator should preserve __doc__."""
        assert "sums dictionary values" in sample_function.__doc__
    
    def test_exception_is_typeerror_subclass(self):
        """DictValidationError should be catchable as TypeError."""
        with pytest.raises(TypeError):
            sample_function({"a": "bad"})
