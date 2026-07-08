"""
API Client - Core module for making HTTP requests with various methods and features.
"""

import requests
import json
import time
from typing import Optional, Dict, Any, Union
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class HTTPMethod(Enum):
    """HTTP Methods."""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"


@dataclass
class APIRequest:
    """API Request object."""
    url: str
    method: HTTPMethod
    headers: Optional[Dict[str, str]] = None
    params: Optional[Dict[str, Any]] = None
    data: Optional[Union[Dict, str]] = None
    json: Optional[Dict] = None
    timeout: int = 30


@dataclass
class APIResponse:
    """API Response object."""
    status_code: int
    headers: Dict[str, str]
    body: Union[Dict, str]
    elapsed_time: float
    request: APIRequest


class APIClient:
    """
    Generic API Client for making HTTP requests.
    Supports GET, POST, PUT, PATCH, DELETE with retry, timeout, and logging.
    """

    def __init__(
        self,
        base_url: str = "",
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: int = 1,
    ):
        """
        Initialize API Client.

        Args:
            base_url: Base URL for API
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
            retry_delay: Delay between retries in seconds
        """
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.session = requests.Session()
        self.auth_handler = None

    def set_auth(self, auth_handler):
        """Set authentication handler."""
        self.auth_handler = auth_handler

    def _build_url(self, endpoint: str) -> str:
        """Build full URL from base URL and endpoint."""
        if endpoint.startswith("http"):
            return endpoint
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def _apply_auth(self, headers: Optional[Dict] = None) -> Dict:
        """Apply authentication to headers."""
        if headers is None:
            headers = {}
        if self.auth_handler:
            return self.auth_handler.apply_auth(headers)
        return headers

    def _log_request(self, method: str, url: str, headers: Dict, data: Any):
        """Log request details."""
        logger.info(f"[REQUEST] {method} {url}")
        logger.debug(f"Headers: {self._mask_sensitive_data(headers)}")
        if data:
            logger.debug(f"Body: {self._mask_sensitive_data(data)}")

    def _log_response(self, status_code: int, elapsed: float, body: Any):
        """Log response details."""
        logger.info(f"[RESPONSE] Status: {status_code} | Time: {elapsed:.2f}s")
        logger.debug(f"Body: {self._mask_sensitive_data(body)}")

    @staticmethod
    def _mask_sensitive_data(data: Any) -> Any:
        """Mask sensitive data in logs."""
        if isinstance(data, dict):
            masked = data.copy()
            sensitive_keys = ["password", "token", "secret", "key", "auth"]
            for key in sensitive_keys:
                if key in masked:
                    masked[key] = "***MASKED***"
            return masked
        return data

    def _parse_response(self, response: requests.Response) -> Union[Dict, str]:
        """Parse response body."""
        try:
            return response.json()
        except ValueError:
            return response.text

    def _request_with_retry(
        self,
        method: HTTPMethod,
        url: str,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        data: Optional[Any] = None,
        timeout: Optional[int] = None,
    ) -> APIResponse:
        """Make request with retry logic."""
        timeout = timeout or self.timeout
        headers = self._apply_auth(headers)
        attempt = 0

        while attempt <= self.max_retries:
            try:
                self._log_request(method.value, url, headers, data)

                start_time = time.time()
                response = self.session.request(
                    method=method.value,
                    url=url,
                    headers=headers,
                    params=params,
                    json=data if isinstance(data, dict) else None,
                    data=data if isinstance(data, str) else None,
                    timeout=timeout,
                )
                elapsed_time = time.time() - start_time

                body = self._parse_response(response)
                self._log_response(response.status_code, elapsed_time, body)

                api_request = APIRequest(
                    url=url,
                    method=method,
                    headers=headers,
                    params=params,
                    data=data,
                    timeout=timeout,
                )

                return APIResponse(
                    status_code=response.status_code,
                    headers=dict(response.headers),
                    body=body,
                    elapsed_time=elapsed_time,
                    request=api_request,
                )

            except requests.exceptions.RequestException as e:
                attempt += 1
                if attempt <= self.max_retries:
                    logger.warning(
                        f"Request failed (attempt {attempt}/{self.max_retries}): {e}"
                    )
                    time.sleep(self.retry_delay)
                else:
                    logger.error(f"Request failed after {self.max_retries} retries: {e}")
                    raise

    def get(
        self,
        endpoint: str,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        timeout: Optional[int] = None,
    ) -> APIResponse:
        """
        Make GET request.

        Args:
            endpoint: API endpoint
            headers: Request headers
            params: Query parameters
            timeout: Request timeout

        Returns:
            APIResponse object
        """
        url = self._build_url(endpoint)
        return self._request_with_retry(
            HTTPMethod.GET, url, headers=headers, params=params, timeout=timeout
        )

    def post(
        self,
        endpoint: str,
        data: Optional[Any] = None,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        timeout: Optional[int] = None,
    ) -> APIResponse:
        """
        Make POST request.

        Args:
            endpoint: API endpoint
            data: Request body
            headers: Request headers
            params: Query parameters
            timeout: Request timeout

        Returns:
            APIResponse object
        """
        url = self._build_url(endpoint)
        return self._request_with_retry(
            HTTPMethod.POST,
            url,
            headers=headers,
            params=params,
            data=data,
            timeout=timeout,
        )

    def put(
        self,
        endpoint: str,
        data: Optional[Any] = None,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        timeout: Optional[int] = None,
    ) -> APIResponse:
        """
        Make PUT request.

        Args:
            endpoint: API endpoint
            data: Request body
            headers: Request headers
            params: Query parameters
            timeout: Request timeout

        Returns:
            APIResponse object
        """
        url = self._build_url(endpoint)
        return self._request_with_retry(
            HTTPMethod.PUT,
            url,
            headers=headers,
            params=params,
            data=data,
            timeout=timeout,
        )

    def patch(
        self,
        endpoint: str,
        data: Optional[Any] = None,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        timeout: Optional[int] = None,
    ) -> APIResponse:
        """
        Make PATCH request.

        Args:
            endpoint: API endpoint
            data: Request body
            headers: Request headers
            params: Query parameters
            timeout: Request timeout

        Returns:
            APIResponse object
        """
        url = self._build_url(endpoint)
        return self._request_with_retry(
            HTTPMethod.PATCH,
            url,
            headers=headers,
            params=params,
            data=data,
            timeout=timeout,
        )

    def delete(
        self,
        endpoint: str,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        timeout: Optional[int] = None,
    ) -> APIResponse:
        """
        Make DELETE request.

        Args:
            endpoint: API endpoint
            headers: Request headers
            params: Query parameters
            timeout: Request timeout

        Returns:
            APIResponse object
        """
        url = self._build_url(endpoint)
        return self._request_with_retry(
            HTTPMethod.DELETE, url, headers=headers, params=params, timeout=timeout
        )

    def close(self):
        """Close session."""
        self.session.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
