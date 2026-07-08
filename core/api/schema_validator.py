"""
Schema validation for API responses.
"""

from typing import Any, Dict
import jsonschema
from jsonschema import validate, ValidationError
import logging

logger = logging.getLogger(__name__)


class SchemaValidator:
    """
    Schema validation using JSON Schema.
    """

    @staticmethod
    def validate_response(response_body: Any, schema: Dict[str, Any]) -> bool:
        """
        Validate response against JSON schema.

        Args:
            response_body: Response body to validate
            schema: JSON schema to validate against

        Returns:
            True if valid, raises ValidationError if invalid
        """
        try:
            validate(instance=response_body, schema=schema)
            logger.info("Response validated successfully against schema")
            return True
        except ValidationError as e:
            logger.error(f"Schema validation failed: {e.message}")
            raise

    @staticmethod
    def validate_field(data: Dict, field_path: str, expected_type: type) -> bool:
        """
        Validate a specific field in response.

        Args:
            data: Response data
            field_path: Dot-notation path to field (e.g., 'user.profile.name')
            expected_type: Expected data type

        Returns:
            True if valid, False otherwise
        """
        value = data
        for key in field_path.split("."):
            if isinstance(value, dict):
                value = value.get(key)
            else:
                logger.warning(f"Cannot traverse path: {field_path}")
                return False

        if value is None:
            logger.warning(f"Field not found: {field_path}")
            return False

        if not isinstance(value, expected_type):
            logger.error(
                f"Field {field_path} has type {type(value).__name__}, "
                f"expected {expected_type.__name__}"
            )
            return False

        logger.info(f"Field {field_path} validation passed")
        return True

    @staticmethod
    def validate_required_fields(data: Dict, required_fields: list) -> bool:
        """
        Validate that required fields are present.

        Args:
            data: Response data
            required_fields: List of required field names

        Returns:
            True if all required fields are present, False otherwise
        """
        missing_fields = [field for field in required_fields if field not in data]

        if missing_fields:
            logger.error(f"Missing required fields: {missing_fields}")
            return False

        logger.info("All required fields present")
        return True

    @staticmethod
    def validate_field_value(data: Dict, field: str, expected_value: Any) -> bool:
        """
        Validate field has expected value.

        Args:
            data: Response data
            field: Field name
            expected_value: Expected value

        Returns:
            True if value matches, False otherwise
        """
        actual_value = data.get(field)

        if actual_value != expected_value:
            logger.error(
                f"Field '{field}' has value '{actual_value}', "
                f"expected '{expected_value}'"
            )
            return False

        logger.info(f"Field '{field}' validation passed")
        return True
