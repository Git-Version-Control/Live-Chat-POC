"""
Custom exceptions for Redis operations.
"""


class QueueOperationError(Exception):
    """Raised when queue operations fail."""

    def __init__(
        self, message: str, operation: str = None, original_error: Exception = None
    ):
        super().__init__(message)
        self.operation = operation
        self.original_error = original_error


class SessionOperationError(Exception):
    """Raised when session operations fail."""

    def __init__(
        self, message: str, session_id: str = None, original_error: Exception = None
    ):
        super().__init__(message)
        self.session_id = session_id
        self.original_error = original_error


class QueueFullError(QueueOperationError):
    """Raised when trying to add to a full queue."""

    def __init__(self, product_id: str, max_size: int):
        message = f"Queue for product {product_id} is full (max size: {max_size})"
        super().__init__(message, operation="add_to_queue")
