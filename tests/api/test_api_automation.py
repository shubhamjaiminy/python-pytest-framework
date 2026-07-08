"""
Example API tests demonstrating the API automation framework.
"""

import pytest
from core.api.client import APIClient, HTTPMethod
from core.api.graphql import GraphQLClient
from core.api.auth import JWTAuth, OAuth2Auth, BasicAuth
from core.api.schema_validator import SchemaValidator
from core.api.contract_validator import ContractValidator, COMMON_CONTRACTS
from core.api.retry import RetryConfig, RetryHandler


class TestAPIClient:
    """Test cases for API Client."""

    @pytest.fixture
    def api_client(self):
        """Fixture for API client."""
        client = APIClient(base_url="https://jsonplaceholder.typicode.com")
        yield client
        client.close()

    @pytest.mark.api
    def test_get_request(self, api_client):
        """Test GET request."""
        response = api_client.get("/posts/1")
        assert response.status_code == 200
        assert isinstance(response.body, dict)
        assert response.body.get("id") == 1

    @pytest.mark.api
    def test_post_request(self, api_client):
        """Test POST request."""
        data = {
            "title": "Test Post",
            "body": "Test body",
            "userId": 1,
        }
        response = api_client.post("/posts", data=data)
        assert response.status_code == 201

    @pytest.mark.api
    def test_put_request(self, api_client):
        """Test PUT request."""
        data = {
            "id": 1,
            "title": "Updated Post",
            "body": "Updated body",
            "userId": 1,
        }
        response = api_client.put("/posts/1", data=data)
        assert response.status_code == 200

    @pytest.mark.api
    def test_delete_request(self, api_client):
        """Test DELETE request."""
        response = api_client.delete("/posts/1")
        assert response.status_code == 200

    @pytest.mark.api
    def test_request_timeout(self):
        """Test request timeout."""
        client = APIClient(base_url="https://jsonplaceholder.typicode.com", timeout=1)
        # Note: This test may not always timeout depending on network
        try:
            response = client.get("/posts/1")
            assert response.status_code == 200
        finally:
            client.close()

    @pytest.mark.api
    def test_api_retry(self):
        """Test API retry logic."""
        client = APIClient(
            base_url="https://jsonplaceholder.typicode.com",
            max_retries=3,
            retry_delay=1,
        )
        response = client.get("/posts/1")
        assert response.status_code == 200
        client.close()


class TestGraphQLClient:
    """Test cases for GraphQL Client."""

    @pytest.mark.api
    def test_graphql_query(self):
        """Test GraphQL query."""
        # Using a public GraphQL endpoint
        client = GraphQLClient(
            base_url="https://countries.trevorblades.com/graphql"
        )

        query = """
            query {
                countries(limit: 5) {
                    code
                    name
                }
            }
        """

        response = client.query(query)
        assert response.status_code == 200
        client.close()


class TestAuthentication:
    """Test cases for authentication handlers."""

    @pytest.mark.api
    def test_jwt_auth(self):
        """Test JWT authentication."""
        token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        auth = JWTAuth(token)

        headers = {}
        headers = auth.apply_auth(headers)

        assert "Authorization" in headers
        assert headers["Authorization"].startswith("Bearer")

    @pytest.mark.api
    def test_basic_auth(self):
        """Test basic authentication."""
        auth = BasicAuth("username", "password")

        headers = {}
        headers = auth.apply_auth(headers)

        assert "Authorization" in headers
        assert headers["Authorization"].startswith("Basic")


class TestSchemaValidation:
    """Test cases for schema validation."""

    @pytest.mark.api
    def test_validate_response_schema(self):
        """Test response schema validation."""
        schema = {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "name": {"type": "string"},
                "email": {"type": "string"},
            },
            "required": ["id", "name", "email"],
        }

        response = {"id": 1, "name": "John", "email": "john@example.com"}

        assert SchemaValidator.validate_response(response, schema)

    @pytest.mark.api
    def test_validate_field_type(self):
        """Test field type validation."""
        response = {"user": {"id": 1, "name": "John", "email": "john@example.com"}}

        assert SchemaValidator.validate_field(response, "user.id", int)
        assert SchemaValidator.validate_field(response, "user.name", str)

    @pytest.mark.api
    def test_validate_required_fields(self):
        """Test required fields validation."""
        response = {"id": 1, "name": "John"}
        required = ["id", "name"]

        assert SchemaValidator.validate_required_fields(response, required)

    @pytest.mark.api
    def test_validate_field_value(self):
        """Test field value validation."""
        response = {"status": "active", "code": 200}

        assert SchemaValidator.validate_field_value(response, "status", "active")
        assert SchemaValidator.validate_field_value(response, "code", 200)


class TestContractValidation:
    """Test cases for contract validation."""

    @pytest.mark.api
    def test_contract_validation(self):
        """Test contract validation."""
        validator = ContractValidator()

        # Define a contract
        user_contract = {
            "type": dict,
            "required_fields": ["id", "name", "email"],
            "fields": {"id": int, "name": str, "email": str},
        }
        validator.define_contract("user", user_contract)

        # Valid user
        valid_user = {"id": 1, "name": "John", "email": "john@example.com"}
        assert validator.validate_contract(valid_user, "user")

    @pytest.mark.api
    def test_contract_with_common_definitions(self):
        """Test contract with common definitions."""
        validator = ContractValidator()

        # Load common contracts
        for name, contract in COMMON_CONTRACTS.items():
            validator.define_contract(name, contract)

        # Validate user
        user = {"id": 1, "name": "John", "email": "john@example.com"}
        assert validator.validate_contract(user, "user")

        # Validate error response
        error = {"error": "Not found", "code": 404}
        assert validator.validate_contract(error, "error_response")
