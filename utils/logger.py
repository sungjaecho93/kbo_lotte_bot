"""로깅 설정"""
import sys
from loguru import logger


def setup_logger(level: str = "INFO", log_file: str | None = None) -> logger:
    logger.remove()
    fmt = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level:8}</level> | {message}"
    logger.add(sys.stderr, format=fmt, level=level)
    if log_file:
        logger.add(log_file, format=fmt, level=level, rotation="10 MB", retention="7 days")
    return logger
