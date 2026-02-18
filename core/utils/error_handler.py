"""
Custom Error Handling System
=============================
Hierarchical exception classes for detailed error reporting and recovery.

Purpose:
--------
Provides application-specific exceptions with structured error information.
Enables granular error handling, logging, and informative API responses.

Error Hierarchy:
- LearningAssistantException (base for all custom exceptions)
  ├─ SearchException (search/discovery failures)
  ├─ WikipediaException (Wikipedia API errors)
  ├─ ExportException (export format/write failures)
  ├─ CacheException (caching system errors)
  └─ ValidationException (input validation errors)

Error Information:
- Error Code: Machine-readable identifier
- Message: Human-readable description
- Details: Additional context (query, reason, format)
- Dict Conversion: Serializable for API responses

Design Philosophy:
- Specific exceptions for different failure modes
- Preserved context (query, reason) for debugging
- JSON-serializable for REST API responses
- Allows granular try/catch handling
- Informative without exposing internals

Usage Pattern:
    try:
        search_results = search("query")
    except SearchException as e:
        logger.error(f"Search failed: {e.message}")
        return {"error": e.error_code, "message": e.message}
"""

from typing import Any, Dict


class LearningAssistantException(Exception):
    """
    Base exception class for all application errors.

    Provides structured error information with machine-readable codes,
    human-readable messages, and contextual details.

    Attributes:
        message (str): Human-readable error description
        error_code (str): Machine identifier for error type
        details (dict): Additional context (query, reason, etc.)
    """

    def __init__(
        self,
        message: str,
        error_code: str = "GENERAL_ERROR",
        details: Dict[str, Any] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert exception to JSON-serializable dictionary.

        Useful for:
        - REST API error responses
        - Logging structured data
        - Frontend error display

        Returns:
            dict: {
                "error": "ERROR_CODE",
                "message": "Human readable message",
                "details": {additional context}
            }

        Example:
            >>> try:
            ...     ...
            ... except SearchException as e:
            ...     response = e.to_dict()
            ...     # Response: {"error": "SEARCH_ERROR", "message": "...", "details": {...}}
        """
        return {
            "error": self.error_code,
            "message": self.message,
            "details": self.details,
        }


class SearchException(LearningAssistantException):
    """
    Exception for search operation failures.

    Use when:
    - Search engine unavailable
    - Network timeout during search
    - Query malformed/invalid
    - No results found (optional)

    Details preserved: search_query
    """

    def __init__(self, message: str, search_query: str = None):
        super().__init__(
            message,
            error_code="SEARCH_ERROR",
            details={"search_query": search_query} if search_query else {},
        )


class WikipediaException(LearningAssistantException):
    """
    Exception for Wikipedia API errors.

    Use when:
    - Wikipedia API unreachable
    - Article not found
    - Language not supported
    - Parsing failed

    Details preserved: reason (why failed)
    """

    def __init__(self, message: str, reason: str = None):
        super().__init__(
            message,
            error_code="WIKIPEDIA_ERROR",
            details={"reason": reason} if reason else {},
        )


class ExportException(LearningAssistantException):
    """
    Exception for export operation failures.

    Use when:
    - Export format unsupported
    - File write failed
    - Insufficient permissions
    - Disk full

    Details preserved: format_type (target format)
    """

    def __init__(self, message: str, format_type: str = None):
        super().__init__(
            message,
            error_code="EXPORT_ERROR",
            details={"format": format_type} if format_type else {},
        )


class CacheException(LearningAssistantException):
    """
    Exception for caching system failures.

    Use when:
    - Cache write failed
    - Redis unavailable
    - Cache corrupted
    - Key collision

    Details preserved: cache_key (affected key)
    """

    def __init__(self, message: str, cache_key: str = None):
        super().__init__(
            message,
            error_code="CACHE_ERROR",
            details={"cache_key": cache_key} if cache_key else {},
        )


class ValidationException(LearningAssistantException):
    """
    Exception for input validation failures.

    Use when:
    - Required field missing
    - Invalid data type
    - Value out of range
    - Format incorrect

    Details preserved: field (which field failed)

    Example:
        >>> if not query or len(query) < 2:
        ...     raise ValidationException("Query too short", field="q", details={"min_length": 2})
    """

    def __init__(self, message: str, field: str = None):
        super().__init__(
            message,
            error_code="VALIDATION_ERROR",
            details={"field": field} if field else {},
        )


class ErrorResponse:
    """Standard error response format"""

    def __init__(self, exception: LearningAssistantException):
        self.error = exception.to_dict()

    def to_dict(self) -> Dict[str, Any]:
        return self.error
