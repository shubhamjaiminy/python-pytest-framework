# API Automation Framework - Complete Documentation Index

## 📚 Documentation Files

### 1. **API_FEATURES_SUMMARY.md** (this directory)
   - Quick overview of all implemented features
   - Code statistics and file structure
   - Feature checklist
   - Usage examples

### 2. **core/api/API_AUTOMATION.md** (comprehensive guide)
   - Detailed feature descriptions
   - Complete usage examples for each feature
   - Best practices
   - Pytest integration examples
   - Error handling patterns
   - Advanced customization

## 🔧 Core Modules

### 1. **core/api/client.py** (339 lines)
**Generic API Client with HTTP Methods**

Classes:
- `HTTPMethod` - Enum for HTTP methods
- `APIRequest` - Request data model
- `APIResponse` - Response data model
- `APIClient` - Main API client class

Key Methods:
- `get()`, `post()`, `put()`, `patch()`, `delete()`
- `_request_with_retry()` - Retry logic with exponential backoff
- `_log_request()`, `_log_response()` - Logging with sensitive data masking

Features:
- Base URL management
- Automatic retry on failures
- Timeout handling
- Request/Response logging
- Context manager support

Example:
```python
client = APIClient(base_url="https://api.example.com", timeout=30, max_retries=3)
response = client.get("/users/1")
print(response.status_code, response.body)
client.close()
```

---

### 2. **core/api/graphql.py** (106 lines)
**GraphQL Client for Queries and Mutations**

Classes:
- `GraphQLClient` - GraphQL API client

Key Methods:
- `query()` - Execute GraphQL queries with variables
- `mutation()` - Execute GraphQL mutations with variables
- `close()` - Clean up resources

Features:
- Variable support
- Operation name specification
- Automatic error handling
- Uses APIClient internally

Example:
```python
client = GraphQLClient(base_url="https://graphql.example.com/graphql")
query = "query { user(id: 1) { id name email } }"
response = client.query(query)
```

---

### 3. **core/api/auth.py** (151 lines)
**Authentication Handlers**

Classes:
- `AuthHandler` - Base authentication handler
- `JWTAuth` - JWT Bearer token authentication
- `OAuth2Auth` - OAuth2 client credentials flow
- `BasicAuth` - Basic username/password authentication

JWT Features:
- Bearer token injection into headers
- Static token decoding
- Token verification options

OAuth2 Features:
- Automatic token refresh
- Token expiry tracking
- Client credentials grant type

BasicAuth Features:
- Base64 encoding
- Automatic header injection

Example:
```python
# JWT
auth = JWTAuth(token="jwt_token_here")
client.set_auth(auth)

# OAuth2
auth = OAuth2Auth(
    client_id="id",
    client_secret="secret",
    token_url="https://auth.example.com/token"
)
client.set_auth(auth)

# Basic
auth = BasicAuth(username="user", password="pass")
client.set_auth(auth)
```

---

### 4. **core/api/retry.py** (162 lines)
**Retry Logic and Configuration**

Classes:
- `RetryConfig` - Retry configuration
- `RetryHandler` - Retry implementation

RetryConfig Parameters:
- `max_attempts` - Maximum retry attempts
- `delay` - Initial delay in seconds
- `backoff_factor` - Exponential backoff multiplier
- `max_delay` - Maximum delay cap
- `retry_on_status_codes` - HTTP codes to retry on

Features:
- Exponential backoff strategy
- Status code based retry
- Exception based retry
- Decorator pattern support

Example:
```python
config = RetryConfig(
    max_attempts=5,
    delay=1,
    backoff_factor=2.0,
    max_delay=60
)
handler = RetryHandler(config)

@handler.retry_on_exception((requests.RequestException,))
def make_api_call():
    return client.get("/endpoint")
```

---

### 5. **core/api/schema_validator.py** (117 lines)
**JSON Schema Validation**

Classes:
- `SchemaValidator` - Schema validation utility

Methods:
- `validate_response()` - Validate entire response against JSON schema
- `validate_field()` - Validate single field type
- `validate_required_fields()` - Check all required fields present
- `validate_field_value()` - Verify field has expected value

Features:
- JSON Schema Draft 7 support
- Detailed error logging
- Field path traversal (dot notation)
- Type checking

Example:
```python
schema = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"}
    },
    "required": ["id", "name"]
}
SchemaValidator.validate_response(response_body, schema)
SchemaValidator.validate_field(response_body, "user.id", int)
SchemaValidator.validate_required_fields(response_body, ["id", "name"])
SchemaValidator.validate_field_value(response_body, "status", "active")
```

---

### 6. **core/api/contract_validator.py** (157 lines)
**API Contract Validation**

Classes:
- `ContractValidator` - Contract definition and validation

Methods:
- `define_contract()` - Define API contract
- `validate_contract()` - Validate response against contract
- `validate_response_list_items()` - Validate list items

Contract Structure:
```python
{
    "type": dict,
    "required_fields": ["id", "name"],
    "fields": {"id": int, "name": str},
    "validators": [custom_validator_func]
}
```

Predefined Contracts:
- `COMMON_CONTRACTS["user"]` - User object
- `COMMON_CONTRACTS["error_response"]` - Error responses
- `COMMON_CONTRACTS["pagination"]` - Paginated responses

Example:
```python
validator = ContractValidator()
user_contract = {
    "type": dict,
    "required_fields": ["id", "name", "email"],
    "fields": {"id": int, "name": str, "email": str}
}
validator.define_contract("user", user_contract)
validator.validate_contract(response_body, "user")
```

---

### 7. **core/api/__init__.py** (25 lines)
**Module Exports**

Public API:
- `APIClient`, `APIRequest`, `APIResponse`, `HTTPMethod`
- `GraphQLClient`
- `JWTAuth`, `OAuth2Auth`, `BasicAuth`, `AuthHandler`
- `SchemaValidator`
- `ContractValidator`, `COMMON_CONTRACTS`
- `RetryConfig`, `RetryHandler`

---

## 🧪 Test Suite

### **tests/api/test_api_automation.py** (217 lines)

Test Classes:
1. **TestAPIClient** - 7 tests
   - Test GET, POST, PUT, DELETE requests
   - Test timeout handling
   - Test retry logic

2. **TestGraphQLClient** - 1 test
   - Test GraphQL query execution

3. **TestAuthentication** - 2 tests
   - Test JWT authentication
   - Test Basic authentication

4. **TestSchemaValidation** - 4 tests
   - Test schema validation
   - Test field type validation
   - Test required fields
   - Test field values

5. **TestContractValidation** - 2 tests
   - Test contract definition
   - Test contract validation

Run Tests:
```bash
# All API tests
pytest tests/api/ -v -m api

# Specific test
pytest tests/api/test_api_automation.py::TestAPIClient::test_get_request -v

# With coverage
pytest tests/api/ -v --cov=core/api
```

---

## 📖 Usage Guide

### Basic Setup
```python
from core.api import APIClient

# Create client
client = APIClient(
    base_url="https://api.example.com",
    timeout=30,
    max_retries=3,
    retry_delay=1
)

# Use context manager for automatic cleanup
with APIClient(base_url="https://api.example.com") as client:
    response = client.get("/endpoint")
```

### HTTP Methods
```python
# GET
response = client.get("/users/1", params={"include": "profile"})

# POST
response = client.post("/users", data={"name": "John", "email": "john@example.com"})

# PUT
response = client.put("/users/1", data={"name": "Jane"})

# PATCH
response = client.patch("/users/1", data={"email": "jane@example.com"})

# DELETE
response = client.delete("/users/1")
```

### Authentication
```python
from core.api import JWTAuth, OAuth2Auth, BasicAuth

# JWT
auth = JWTAuth(token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...")
client.set_auth(auth)

# OAuth2
auth = OAuth2Auth(
    client_id="client_id",
    client_secret="client_secret",
    token_url="https://auth.example.com/token"
)
client.set_auth(auth)

# Basic
auth = BasicAuth(username="user", password="password")
client.set_auth(auth)
```

### Response Handling
```python
response = client.get("/users/1")

# Access response data
print(response.status_code)      # HTTP status code
print(response.body)            # Response body (dict or string)
print(response.headers)         # Response headers
print(response.elapsed_time)    # Request time in seconds
print(response.request)         # Original request object
```

### Validation
```python
from core.api import SchemaValidator, ContractValidator

# Schema validation
schema = {"type": "object", "properties": {...}}
SchemaValidator.validate_response(response.body, schema)

# Contract validation
validator = ContractValidator()
validator.define_contract("user", contract_def)
validator.validate_contract(response.body, "user")
```

---

## 🚀 Advanced Features

### Custom Validators
```python
def custom_validator(response):
    return response.get('status') == 'success'

contract = {
    "type": dict,
    "validators": [custom_validator]
}
validator.define_contract("custom", contract)
```

### Retry Configuration
```python
from core.api import RetryConfig, RetryHandler

config = RetryConfig(
    max_attempts=5,
    delay=2,
    backoff_factor=2.0,
    max_delay=60,
    retry_on_status_codes=(408, 429, 500, 502, 503, 504)
)
```

### Error Handling
```python
import requests
from core.api import APIClient

try:
    response = client.get("/endpoint")
except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.ConnectionError:
    print("Connection failed")
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
```

---

## 📋 Configuration

### Environment Config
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

### Usage in Tests
```python
@pytest.fixture
def api_client(env_config):
    return APIClient(
        base_url=env_config['api']['base_url'],
        timeout=env_config['api']['timeout'],
        max_retries=env_config['api']['retries']
    )
```

---

## ✨ Best Practices

1. **Always use context managers** for automatic resource cleanup
2. **Validate all responses** using schema or contract validation
3. **Configure retries appropriately** based on API reliability
4. **Use authentication handlers** to keep credentials secure
5. **Enable logging** for debugging and monitoring
6. **Mask sensitive data** (automatic in framework)
7. **Test error scenarios** with contract validation
8. **Document contracts** for API specifications

---

## 🔍 Logging

Automatic logging includes:
- Request method and URL
- Request headers (sensitive data masked)
- Request body
- Response status code
- Response time
- Response body

Configure logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 📞 Support

For more information:
- See [API_AUTOMATION.md](API_AUTOMATION.md) for comprehensive guide
- Check [test_api_automation.py](../../tests/api/test_api_automation.py) for examples
- Review individual module docstrings for API details

---

**Framework Version**: 1.0  
**Last Updated**: 2024  
**Status**: Production Ready ✅
