# API Automation Framework

A comprehensive API automation framework with support for multiple HTTP methods, authentication, validation, and advanced features.

## Features

### 1. **Generic API Client**
- Support for all HTTP methods: GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS
- Automatic retry logic with exponential backoff
- Request/Response timeout handling
- Request and Response logging
- Context manager support

### 2. **GraphQL Support**
- Execute GraphQL queries and mutations
- Variable support
- Operation name specification
- Automatic error handling

### 3. **Authentication**
- **JWT (JSON Web Tokens)** - Bearer token authentication
- **OAuth2** - Client credentials flow with token refresh
- **Basic Auth** - Username/password authentication
- Extensible authentication framework

### 4. **Retry Logic**
- Configurable maximum attempts
- Exponential backoff strategy
- Customizable status codes to retry on
- Exception-based retry support

### 5. **Schema Validation**
- JSON Schema validation
- Field type validation
- Required field validation
- Field value validation

### 6. **Contract Validation**
- Define API contracts
- Validate responses against contracts
- List item contract validation
- Custom validator support

## Usage Examples

### Basic API Client

```python
from core.api import APIClient

# Create client
client = APIClient(base_url="https://api.example.com")

# GET request
response = client.get("/users/1")
print(f"Status: {response.status_code}")
print(f"Body: {response.body}")

# POST request
data = {"name": "John", "email": "john@example.com"}
response = client.post("/users", data=data)

# PUT request
response = client.put("/users/1", data=data)

# PATCH request
response = client.patch("/users/1", data={"name": "Jane"})

# DELETE request
response = client.delete("/users/1")

# Close connection
client.close()
```

### Context Manager

```python
from core.api import APIClient

# Automatic cleanup with context manager
with APIClient(base_url="https://api.example.com") as client:
    response = client.get("/users/1")
    print(response.body)
# Connection automatically closed
```

### JWT Authentication

```python
from core.api import APIClient, JWTAuth

# Create client with JWT
auth = JWTAuth(token="your_jwt_token_here")
client = APIClient(base_url="https://api.example.com")
client.set_auth(auth)

# JWT token automatically added to Authorization header
response = client.get("/protected-endpoint")
```

### OAuth2 Authentication

```python
from core.api import APIClient, OAuth2Auth

# Create client with OAuth2
auth = OAuth2Auth(
    client_id="your_client_id",
    client_secret="your_client_secret",
    token_url="https://auth.example.com/token"
)
client = APIClient(base_url="https://api.example.com")
client.set_auth(auth)

# Token automatically obtained and refreshed as needed
response = client.get("/protected-endpoint")
```

### Basic Authentication

```python
from core.api import APIClient, BasicAuth

# Create client with Basic Auth
auth = BasicAuth(username="user", password="pass")
client = APIClient(base_url="https://api.example.com")
client.set_auth(auth)

response = client.get("/endpoint")
```

### GraphQL Client

```python
from core.api import GraphQLClient

client = GraphQLClient(base_url="https://graphql.example.com/graphql")

# Execute query
query = """
    query GetUser($id: ID!) {
        user(id: $id) {
            id
            name
            email
        }
    }
"""

variables = {"id": "123"}
response = client.query(query, variables=variables)

# Execute mutation
mutation = """
    mutation CreateUser($name: String!, $email: String!) {
        createUser(name: $name, email: $email) {
            id
            name
            email
        }
    }
"""

variables = {"name": "John", "email": "john@example.com"}
response = client.mutation(mutation, variables=variables)
```

### Retry Logic

```python
from core.api import APIClient, RetryConfig

# Configure retry
config = RetryConfig(
    max_attempts=5,
    delay=2,
    backoff_factor=2.0,
    max_delay=60,
    retry_on_status_codes=(408, 429, 500, 502, 503, 504)
)

client = APIClient(
    base_url="https://api.example.com",
    max_retries=config.max_attempts,
    retry_delay=config.delay
)

# Request automatically retried on failure
response = client.get("/endpoint")
```

### Schema Validation

```python
from core.api import APIClient, SchemaValidator

client = APIClient(base_url="https://api.example.com")

# Get response
response = client.get("/users/1")

# Define schema
schema = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"},
        "email": {"type": "string"}
    },
    "required": ["id", "name", "email"]
}

# Validate response
SchemaValidator.validate_response(response.body, schema)

# Validate specific field
SchemaValidator.validate_field(response.body, "name", str)

# Validate required fields
SchemaValidator.validate_required_fields(
    response.body,
    ["id", "name", "email"]
)

# Validate field value
SchemaValidator.validate_field_value(response.body, "status", "active")
```

### Contract Validation

```python
from core.api import APIClient, ContractValidator

client = APIClient(base_url="https://api.example.com")

# Create validator
validator = ContractValidator()

# Define contract
user_contract = {
    "type": dict,
    "required_fields": ["id", "name", "email"],
    "fields": {
        "id": int,
        "name": str,
        "email": str
    }
}

validator.define_contract("user", user_contract)

# Get response
response = client.get("/users/1")

# Validate against contract
validator.validate_contract(response.body, "user")

# Validate list of items
response = client.get("/users")
validator.validate_response_list_items(response.body, "user")
```

### Common Contracts

```python
from core.api import ContractValidator, COMMON_CONTRACTS

validator = ContractValidator()

# Load common contracts
for name, contract in COMMON_CONTRACTS.items():
    validator.define_contract(name, contract)

# Available contracts:
# - "user": Standard user object contract
# - "error_response": Standard error response contract
# - "pagination": Standard paginated response contract
```

### Timeout Handling

```python
from core.api import APIClient

# Create client with timeout
client = APIClient(
    base_url="https://api.example.com",
    timeout=30  # 30 seconds
)

# Specific timeout for request
response = client.get("/slow-endpoint", timeout=60)
```

### Request/Response Logging

```python
import logging

# Configure logging to see request/response details
logging.basicConfig(level=logging.DEBUG)

from core.api import APIClient

client = APIClient(base_url="https://api.example.com")

# Logs will automatically show:
# - Request method, URL, headers (with sensitive data masked)
# - Response status code and time
# - Request/Response bodies
response = client.get("/endpoint")
```

## API Response Object

All API methods return an `APIResponse` object with the following properties:

```python
response.status_code      # HTTP status code
response.headers         # Response headers dict
response.body            # Parsed response body (dict or string)
response.elapsed_time    # Request time in seconds
response.request         # Original APIRequest object
```

## HTTP Methods

### GET

```python
response = client.get(
    "/endpoint",
    headers={"Custom-Header": "value"},
    params={"filter": "active"},
    timeout=30
)
```

### POST

```python
response = client.post(
    "/endpoint",
    data={"key": "value"},
    headers={"Content-Type": "application/json"},
    params={"notify": "true"}
)
```

### PUT

```python
response = client.put(
    "/endpoint/123",
    data={"key": "updated_value"}
)
```

### PATCH

```python
response = client.patch(
    "/endpoint/123",
    data={"key": "partial_update"}
)
```

### DELETE

```python
response = client.delete(
    "/endpoint/123",
    params={"force": "true"}
)
```

## Best Practices

1. **Use Context Managers**: Always use context managers for automatic resource cleanup
   ```python
   with APIClient(base_url="...") as client:
       response = client.get("/endpoint")
   ```

2. **Validate Responses**: Always validate API responses using schema or contract validation
   ```python
   SchemaValidator.validate_response(response.body, schema)
   ```

3. **Use Meaningful Base URLs**: Keep base URLs in configuration
   ```python
   base_url = config.get('api.base_url')
   client = APIClient(base_url=base_url)
   ```

4. **Handle Sensitive Data**: Framework automatically masks sensitive headers in logs
   - Passwords, tokens, secrets are masked with `***MASKED***`

5. **Configure Retries Appropriately**: Adjust retry config based on API reliability
   ```python
   config = RetryConfig(max_attempts=3, delay=1, backoff_factor=2.0)
   ```

6. **Use Authentication Handlers**: Keep credentials separate from code
   ```python
   auth = JWTAuth(token=os.getenv('API_TOKEN'))
   client.set_auth(auth)
   ```

## Pytest Integration

### Test API GET Request

```python
@pytest.mark.api
def test_get_user(api_client):
    response = api_client.get("/users/1")
    assert response.status_code == 200
    assert response.body['id'] == 1
```

### Test API POST Request

```python
@pytest.mark.api
def test_create_user(api_client):
    data = {"name": "John", "email": "john@example.com"}
    response = api_client.post("/users", data=data)
    assert response.status_code == 201
```

### Test With Validation

```python
@pytest.mark.api
def test_user_contract(api_client, contract_validator):
    response = api_client.get("/users/1")
    contract_validator.validate_contract(response.body, "user")
```

## Error Handling

```python
from core.api import APIClient
import requests

try:
    client = APIClient(base_url="https://api.example.com")
    response = client.get("/endpoint")
except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.ConnectionError:
    print("Connection error")
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
finally:
    client.close()
```

## Advanced: Custom Validators

```python
from core.api import ContractValidator

def custom_validator(response):
    """Custom validation logic."""
    return response.get('status') in ['active', 'pending']

validator = ContractValidator()
contract = {
    "type": dict,
    "validators": [custom_validator]
}
validator.define_contract("custom", contract)
```

## Configuration

Configure API client behavior via environment or config files:

```yaml
# config/dev.yaml
api:
  base_url: http://localhost:8000
  timeout: 30
  retries: 3

# config/prod.yaml
api:
  base_url: https://api.example.com
  timeout: 45
  retries: 5
```

Usage in tests:

```python
@pytest.fixture
def api_client(env_config):
    return APIClient(
        base_url=env_config['api']['base_url'],
        timeout=env_config['api']['timeout'],
        max_retries=env_config['api']['retries']
    )
```
