"""Tests for logging configuration utilities."""

import logging
from io import StringIO
from unittest.mock import patch

from shared.logging_config import (
    log_data_processing_stats,
    log_request_info,
    setup_logger,
)


class TestSetupLogger:
    """Test cases for setup_logger function."""

    def test_setup_logger_basic(self):
        """Test basic logger setup."""
        logger = setup_logger("test_logger")
        assert logger.name == "test_logger"
        assert logger.level == logging.INFO
        assert len(logger.handlers) == 1

    def test_setup_logger_custom_level(self):
        """Test logger setup with custom level."""
        logger = setup_logger("test_logger", level="DEBUG")
        assert logger.level == logging.DEBUG

    def test_setup_logger_custom_format(self):
        """Test logger setup with custom format."""
        custom_format = "%(name)s - %(message)s"
        logger = setup_logger("test_logger", format_string=custom_format)
        handler = logger.handlers[0]
        assert handler.formatter._fmt == custom_format

    def test_setup_logger_no_duplicate_handlers(self):
        """Test that logger doesn't get duplicate handlers."""
        logger1 = setup_logger("test_logger")
        logger2 = setup_logger("test_logger")
        assert len(logger1.handlers) == 1
        assert len(logger2.handlers) == 1
        assert logger1 is logger2


class TestLogRequestInfo:
    """Test cases for log_request_info function."""

    def test_log_request_info(self):
        """Test logging request information."""
        logger = setup_logger("test_logger")

        # Capture the logger's output by replacing its handler
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            # Update the handler to use the mocked stdout
            logger.handlers[0].stream = mock_stdout
            log_request_info(logger, "GET", "/health", 200, 0.123)
            output = mock_stdout.getvalue()
            assert "GET /health - 200 - 0.123s" in output


class TestLogDataProcessingStats:
    """Test cases for log_data_processing_stats function."""

    def test_log_data_processing_stats(self):
        """Test logging data processing statistics."""
        logger = setup_logger("test_logger")

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            # Update the handler to use the mocked stdout
            logger.handlers[0].stream = mock_stdout
            log_data_processing_stats(logger, "aggregate", 100, 2.5)
            output = mock_stdout.getvalue()
            assert "aggregate: 100 records in 2.50s (40.0 records/sec)" in output

    def test_log_data_processing_stats_zero_duration(self):
        """Test logging with zero duration."""
        logger = setup_logger("test_logger")

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            # Update the handler to use the mocked stdout
            logger.handlers[0].stream = mock_stdout
            log_data_processing_stats(logger, "filter", 50, 0.0)
            output = mock_stdout.getvalue()
            assert "filter: 50 records in 0.00s (0.0 records/sec)" in output
