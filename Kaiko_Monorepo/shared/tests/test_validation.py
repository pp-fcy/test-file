"""Tests for validation utilities."""

import pandas as pd
import pytest

from shared.validation import (
    sanitize_input_data,
    validate_dataframe_schema,
    validate_numeric_range,
)


class TestValidateDataframeSchema:
    """Test cases for validate_dataframe_schema function."""

    def test_valid_schema(self):
        """Test validation with all required columns present."""
        df = pd.DataFrame({"col1": [1, 2], "col2": ["a", "b"]})
        assert validate_dataframe_schema(df, ["col1", "col2"]) is True

    def test_missing_columns(self):
        """Test validation with missing required columns."""
        df = pd.DataFrame({"col1": [1, 2]})
        with pytest.raises(ValueError, match="Missing required columns"):
            validate_dataframe_schema(df, ["col1", "col2"])

    def test_empty_required_columns(self):
        """Test validation with no required columns."""
        df = pd.DataFrame({"col1": [1, 2]})
        assert validate_dataframe_schema(df, []) is True


class TestValidateNumericRange:
    """Test cases for validate_numeric_range function."""

    def test_value_in_range(self):
        """Test validation with value within range."""
        assert validate_numeric_range(5.0, 0.0, 10.0) is True

    def test_value_below_minimum(self):
        """Test validation with value below minimum."""
        with pytest.raises(ValueError, match="Value 2.0 below minimum 5.0"):
            validate_numeric_range(2.0, 5.0, 10.0)

    def test_value_above_maximum(self):
        """Test validation with value above maximum."""
        with pytest.raises(ValueError, match="Value 15.0 above maximum 10.0"):
            validate_numeric_range(15.0, 5.0, 10.0)

    def test_no_bounds(self):
        """Test validation with no bounds specified."""
        assert validate_numeric_range(100.0) is True

    def test_only_minimum(self):
        """Test validation with only minimum bound."""
        assert validate_numeric_range(5.0, min_val=0.0) is True
        with pytest.raises(ValueError):
            validate_numeric_range(-1.0, min_val=0.0)

    def test_only_maximum(self):
        """Test validation with only maximum bound."""
        assert validate_numeric_range(5.0, max_val=10.0) is True
        with pytest.raises(ValueError):
            validate_numeric_range(15.0, max_val=10.0)


class TestSanitizeInputData:
    """Test cases for sanitize_input_data function."""

    def test_sanitize_basic(self):
        """Test basic sanitization."""
        data = {"Name": "John", "Age": 30, "City": "New York"}
        result = sanitize_input_data(data)
        expected = {"name": "John", "age": 30, "city": "New York"}
        assert result == expected

    def test_sanitize_with_nulls(self):
        """Test sanitization with null values."""
        data = {"Name": "John", "Age": None, "City": "New York", "Country": None}
        result = sanitize_input_data(data)
        expected = {"name": "John", "city": "New York"}
        assert result == expected

    def test_sanitize_with_whitespace(self):
        """Test sanitization with whitespace in keys."""
        data = {"  Name  ": "John", " Age ": 30}
        result = sanitize_input_data(data)
        expected = {"name": "John", "age": 30}
        assert result == expected

    def test_sanitize_empty_dict(self):
        """Test sanitization with empty dictionary."""
        result = sanitize_input_data({})
        assert result == {}

    def test_sanitize_all_nulls(self):
        """Test sanitization with all null values."""
        data = {"Name": None, "Age": None}
        result = sanitize_input_data(data)
        assert result == {}
