import logging
import sys


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """
    Configure and return the MindSpaceAI application logger.

    The configuration is intentionally simple so every backend component
    can use the same logging behavior during development and testing.
    """
    logger = logging.getLogger("mindspaceai")

    if logger.handlers:
        logger.setLevel(level)
        return logger

    logger.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    handler.setFormatter(formatter)

    logger.addHandler(handler)
    logger.propagate = False

    return logger


logger = setup_logging()


def get_logger(name: str) -> logging.Logger:
    """Return a child logger under the MindSpaceAI application logger."""
    return logger.getChild(name)
