"""
Global pytest configuration and fixtures.
"""

import pytest
import logging
from pathlib import Path
import yaml


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


@pytest.fixture(scope="session")
def config():
    """Load test configuration."""
    config_path = Path(__file__).parent / "config" / "config.yaml"
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="session")
def env_config(request):
    """Load environment-specific configuration."""
    env = request.config.getoption("--env", default="dev")
    config_path = Path(__file__).parent / "config" / f"{env}.yaml"
    
    if config_path.exists():
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    logger.warning(f"Config file {config_path} not found. Using default config.")
    return None


def pytest_addoption(parser):
    """Add custom command-line options."""
    parser.addoption(
        "--env",
        action="store",
        default="dev",
        help="Environment configuration: dev, qa, stage, prod"
    )


@pytest.fixture(autouse=True)
def log_test_info(request):
    """Log test information."""
    logger.info(f"Starting test: {request.node.name}")
    yield
    logger.info(f"Completed test: {request.node.name}")
