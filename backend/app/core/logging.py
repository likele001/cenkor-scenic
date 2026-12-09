import logging
import os
from logging.handlers import TimedRotatingFileHandler

from app.core.config import settings

_log_dir = settings.LOG_DIR
os.makedirs(_log_dir, exist_ok=True)

_app_handler = TimedRotatingFileHandler(
    os.path.join(_log_dir, "app.log"), when="midnight", backupCount=30, encoding="utf-8"
)
_app_handler.setLevel(logging.INFO)

_error_handler = TimedRotatingFileHandler(
    os.path.join(_log_dir, "error.log"), when="midnight", backupCount=30, encoding="utf-8"
)
_error_handler.setLevel(logging.ERROR)

_audit_handler = TimedRotatingFileHandler(
    os.path.join(_log_dir, "audit.log"), when="midnight", backupCount=90, encoding="utf-8"
)
_audit_handler.setLevel(logging.INFO)

_app_logger = logging.getLogger("app")
_app_logger.setLevel(logging.INFO)
_app_logger.addHandler(_app_handler)
_app_logger.addHandler(_error_handler)
_app_logger.propagate = False

_error_logger = logging.getLogger("error")
_error_logger.setLevel(logging.ERROR)
_error_logger.addHandler(_error_handler)
_error_logger.propagate = False

_audit_logger = logging.getLogger("audit")
_audit_logger.setLevel(logging.INFO)
_audit_logger.addHandler(_audit_handler)
_audit_logger.propagate = False
