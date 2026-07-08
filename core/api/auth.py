"""
Authentication handlers for JWT and OAuth2.
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional
import jwt
import requests
import time
import logging

logger = logging.getLogger(__name__)


class AuthHandler(ABC):
    """Base authentication handler."""

    @abstractmethod
    def apply_auth(self, headers: Dict[str, str]) -> Dict[str, str]:
        """Apply authentication to headers."""
        pass


class JWTAuth(AuthHandler):
    """
    JWT Authentication handler.
    """

    def __init__(self, token: str):
        """
        Initialize JWT Auth.

        Args:
            token: JWT token
        """
        self.token = token

    def apply_auth(self, headers: Dict[str, str]) -> Dict[str, str]:
        """Apply JWT token to Authorization header."""
        headers["Authorization"] = f"Bearer {self.token}"
        return headers

    @staticmethod
    def decode(token: str, secret: Optional[str] = None, verify: bool = False) -> Dict:
        """
        Decode JWT token.

        Args:
            token: JWT token
            secret: Secret key for verification
            verify: Whether to verify signature

        Returns:
            Decoded payload
        """
        try:
            if verify and secret:
                return jwt.decode(token, secret, algorithms=["HS256"])
            else:
                return jwt.decode(token, options={"verify_signature": False})
        except Exception as e:
            logger.error(f"Failed to decode JWT: {e}")
            raise


class OAuth2Auth(AuthHandler):
    """
    OAuth2 Authentication handler.
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        token_url: str,
        grant_type: str = "client_credentials",
    ):
        """
        Initialize OAuth2 Auth.

        Args:
            client_id: OAuth2 client ID
            client_secret: OAuth2 client secret
            token_url: Token endpoint URL
            grant_type: OAuth2 grant type
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.token_url = token_url
        self.grant_type = grant_type
        self.token = None
        self.token_expiry = None

    def _refresh_token(self):
        """Refresh OAuth2 token."""
        try:
            payload = {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "grant_type": self.grant_type,
            }
            response = requests.post(self.token_url, data=payload)
            response.raise_for_status()

            data = response.json()
            self.token = data.get("access_token")
            expires_in = data.get("expires_in", 3600)
            self.token_expiry = time.time() + expires_in

            logger.info("OAuth2 token refreshed successfully")
        except Exception as e:
            logger.error(f"Failed to refresh OAuth2 token: {e}")
            raise

    def apply_auth(self, headers: Dict[str, str]) -> Dict[str, str]:
        """Apply OAuth2 token to Authorization header."""
        # Refresh token if expired or not set
        if self.token is None or (
            self.token_expiry and time.time() > self.token_expiry
        ):
            self._refresh_token()

        headers["Authorization"] = f"Bearer {self.token}"
        return headers


class BasicAuth(AuthHandler):
    """
    Basic Authentication handler.
    """

    def __init__(self, username: str, password: str):
        """
        Initialize Basic Auth.

        Args:
            username: Username
            password: Password
        """
        self.username = username
        self.password = password

    def apply_auth(self, headers: Dict[str, str]) -> Dict[str, str]:
        """Apply basic auth to Authorization header."""
        import base64

        credentials = base64.b64encode(
            f"{self.username}:{self.password}".encode()
        ).decode()
        headers["Authorization"] = f"Basic {credentials}"
        return headers
