"""
Retry logic for API requests.
"""

import time
import logging
from typing import Callable, Any, Type, Tuple
from functools import wraps

logger = logging.getLogger(__name__)


class RetryConfig:
    """Configuration for retry logic."""

    def __init__(
        self,
        max_attempts: int = 3,
        delay: int = 1,
        backoff_factor: float = 1.0,
        max_delay: int = 60,
        retry_on_status_codes: Tuple[int, ...] = (408, 429, 500, 502, 503, 504),
    ):
        """
        Initialize retry configuration.

        Args:
            max_attempts: Maximum number of attempts
            delay: Initial delay between retries in seconds
            backoff_factor: Multiplier for delay on each retry
            max_delay: Maximum delay between retries
            retry_on_status_codes: HTTP status codes to retry on
        """
        self.max_attempts = max_attempts
        self.delay = delay
        self.backoff_factor = backoff_factor
        self.max_delay = max_delay
        self.retry_on_status_codes = retry_on_status_codes


class RetryHandler:
    """Handler for retry logic."""

    def __init__(self, config: RetryConfig = None):
        """
        Initialize retry handler.

        Args:
            config: RetryConfig object
        """
        self.config = config or RetryConfig()

    def retry(self, func: Callable) -> Callable:
        """
        Decorator for retry logic.

        Args:
            func: Function to retry

        Returns:
            Decorated function
        """

        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            current_delay = self.config.delay

            for attempt in range(1, self.config.max_attempts + 1):
                try:
                    logger.debug(f"Attempt {attempt}/{self.config.max_attempts}")
                    result = func(*args, **kwargs)

                    # Check if result has status_code attribute (for API responses)
                    if (
                        hasattr(result, "status_code")
                        and result.status_code
                        not in self.config.retry_on_status_codes
                    ):
                        return result
                    elif not hasattr(result, "status_code"):
                        return result

                    # Status code is in retry list
                    if attempt < self.config.max_attempts:
                        logger.warning(
                            f"Status code {result.status_code}, retrying in {current_delay}s"
                        )
                        time.sleep(current_delay)
                        current_delay = min(
                            current_delay * self.config.backoff_factor,
                            self.config.max_delay,
                        )
                    else:
                        return result

                except Exception as e:
                    last_exception = e
                    if attempt < self.config.max_attempts:
                        logger.warning(
                            f"Attempt {attempt} failed: {e}. "
                            f"Retrying in {current_delay}s"
                        )
                        time.sleep(current_delay)
                        current_delay = min(
                            current_delay * self.config.backoff_factor,
                            self.config.max_delay,
                        )
                    else:
                        logger.error(
                            f"All {self.config.max_attempts} attempts failed"
                        )
                        raise

            if last_exception:
                raise last_exception
            return None

        return wrapper

    def retry_on_exception(
        self,
        exception_types: Tuple[Type[Exception], ...] = (Exception,),
    ) -> Callable:
        """
        Decorator for retry on specific exceptions.

        Args:
            exception_types: Exception types to retry on

        Returns:
            Decorator function
        """

        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs) -> Any:
                current_delay = self.config.delay

                for attempt in range(1, self.config.max_attempts + 1):
                    try:
                        return func(*args, **kwargs)
                    except exception_types as e:
                        if attempt < self.config.max_attempts:
                            logger.warning(
                                f"Attempt {attempt} failed with {type(e).__name__}: {e}. "
                                f"Retrying in {current_delay}s"
                            )
                            time.sleep(current_delay)
                            current_delay = min(
                                current_delay * self.config.backoff_factor,
                                self.config.max_delay,
                            )
                        else:
                            logger.error(
                                f"All {self.config.max_attempts} attempts failed"
                            )
                            raise

            return wrapper

        return decorator
