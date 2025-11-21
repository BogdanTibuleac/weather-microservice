import logging
from gateway.core.log_config import setup_logging

def test_logger_initialization():
    setup_logging()
    logger = logging.getLogger("gateway")
    assert logger is not None
    assert any(isinstance(h, logging.Handler) for h in logger.handlers)
