"""
Contract validation for API responses.
"""

from typing import Any, Dict, List, Callable
import logging

logger = logging.getLogger(__name__)


class ContractValidator:
    """
    Contract validation for API responses.
    Validates that responses match expected contracts.
    """

    def __init__(self):
        """Initialize contract validator."""
        self.contracts = {}

    def define_contract(self, name: str, contract: Dict[str, Any]):
        """
        Define a contract.

        Args:
            name: Contract name
            contract: Contract definition (schema, rules, etc.)
        """
        self.contracts[name] = contract
        logger.info(f"Contract defined: {name}")

    def validate_contract(self, response_body: Any, contract_name: str) -> bool:
        """
        Validate response against a defined contract.

        Args:
            response_body: Response to validate
            contract_name: Name of contract to validate against

        Returns:
            True if valid, False otherwise
        """
        if contract_name not in self.contracts:
            logger.error(f"Contract not found: {contract_name}")
            return False

        contract = self.contracts[contract_name]
        return self._validate_against_contract(response_body, contract)

    def _validate_against_contract(
        self, response_body: Any, contract: Dict[str, Any]
    ) -> bool:
        """
        Validate response against contract definition.

        Args:
            response_body: Response to validate
            contract: Contract definition

        Returns:
            True if valid, False otherwise
        """
        # Validate response type
        if "type" in contract:
            expected_type = contract["type"]
            if not isinstance(response_body, expected_type):
                logger.error(
                    f"Response type mismatch: expected {expected_type.__name__}, "
                    f"got {type(response_body).__name__}"
                )
                return False

        # Validate required fields
        if "required_fields" in contract:
            required = contract["required_fields"]
            if isinstance(response_body, dict):
                missing = [f for f in required if f not in response_body]
                if missing:
                    logger.error(f"Missing required fields: {missing}")
                    return False

        # Validate field types
        if "fields" in contract:
            fields_contract = contract["fields"]
            if isinstance(response_body, dict):
                for field_name, field_type in fields_contract.items():
                    if field_name in response_body:
                        value = response_body[field_name]
                        if not isinstance(value, field_type):
                            logger.error(
                                f"Field '{field_name}' type mismatch: "
                                f"expected {field_type.__name__}, "
                                f"got {type(value).__name__}"
                            )
                            return False

        # Validate with custom validators
        if "validators" in contract:
            validators = contract["validators"]
            for validator_func in validators:
                if not validator_func(response_body):
                    logger.error(f"Custom validator failed for contract")
                    return False

        logger.info("Contract validation passed")
        return True

    def validate_response_list_items(
        self, response_items: List[Any], contract_name: str
    ) -> bool:
        """
        Validate each item in a list response.

        Args:
            response_items: List of items to validate
            contract_name: Contract name

        Returns:
            True if all items valid, False otherwise
        """
        if not isinstance(response_items, list):
            logger.error("Response is not a list")
            return False

        if contract_name not in self.contracts:
            logger.error(f"Contract not found: {contract_name}")
            return False

        contract = self.contracts[contract_name]

        for index, item in enumerate(response_items):
            if not self._validate_against_contract(item, contract):
                logger.error(f"Item {index} failed contract validation")
                return False

        logger.info(f"All {len(response_items)} items passed contract validation")
        return True


# Example contract definitions
COMMON_CONTRACTS = {
    "user": {
        "type": dict,
        "required_fields": ["id", "name", "email"],
        "fields": {"id": int, "name": str, "email": str},
    },
    "error_response": {
        "type": dict,
        "required_fields": ["error", "code"],
        "fields": {"error": str, "code": int},
    },
    "pagination": {
        "type": dict,
        "required_fields": ["items", "page", "total"],
        "fields": {"items": list, "page": int, "total": int},
    },
}
