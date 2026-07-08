"""
GraphQL Client - Support for GraphQL queries and mutations.
"""

import json
from typing import Optional, Dict, Any
from core.api.client import APIClient, APIResponse
import logging

logger = logging.getLogger(__name__)


class GraphQLClient:
    """
    GraphQL Client for making GraphQL queries and mutations.
    """

    def __init__(self, base_url: str, **kwargs):
        """
        Initialize GraphQL Client.

        Args:
            base_url: GraphQL endpoint URL
            **kwargs: Additional arguments for APIClient
        """
        self.api_client = APIClient(base_url=base_url, **kwargs)

    def query(
        self,
        query: str,
        variables: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict] = None,
        operation_name: Optional[str] = None,
    ) -> APIResponse:
        """
        Execute GraphQL query.

        Args:
            query: GraphQL query string
            variables: Query variables
            headers: Request headers
            operation_name: Operation name

        Returns:
            APIResponse object
        """
        payload = {
            "query": query,
        }
        if variables:
            payload["variables"] = variables
        if operation_name:
            payload["operationName"] = operation_name

        logger.debug(f"Executing GraphQL query: {operation_name or 'unnamed'}")
        return self.api_client.post(
            "/",
            data=payload,
            headers=headers or {"Content-Type": "application/json"},
        )

    def mutation(
        self,
        mutation: str,
        variables: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict] = None,
        operation_name: Optional[str] = None,
    ) -> APIResponse:
        """
        Execute GraphQL mutation.

        Args:
            mutation: GraphQL mutation string
            variables: Mutation variables
            headers: Request headers
            operation_name: Operation name

        Returns:
            APIResponse object
        """
        payload = {
            "query": mutation,
        }
        if variables:
            payload["variables"] = variables
        if operation_name:
            payload["operationName"] = operation_name

        logger.debug(f"Executing GraphQL mutation: {operation_name or 'unnamed'}")
        return self.api_client.post(
            "/",
            data=payload,
            headers=headers or {"Content-Type": "application/json"},
        )

    def close(self):
        """Close the underlying API client."""
        self.api_client.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
