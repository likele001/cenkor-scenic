import os
from pathlib import Path
from typing import Optional

import yaml
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "cenkor-scenic"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    DATABASE_URL: str = "mysql+pymysql://scenic:li2345678@localhost:3306/scenic"
    REDIS_URL: str = "redis://localhost:6379/0"

    JWT_SECRET: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    STORAGE_TYPE: str = "local"
    STORAGE_LOCAL_PATH: str = "/www/wwwroot/cenkor-scenic/uploads"
    STORAGE_S3_ENDPOINT: Optional[str] = None
    STORAGE_S3_BUCKET: Optional[str] = None
    STORAGE_S3_ACCESS_KEY: Optional[str] = None
    STORAGE_S3_SECRET_KEY: Optional[str] = None

    LOG_DIR: str = "/www/wwwroot/cenkor-scenic/logs"

    EXTENSIONS_ENABLED: bool = True
    EXTENSIONS_DIR: str = "/www/wwwroot/cenkor-scenic/backend/extensions"
    EXTENSIONS_LOCAL_ALLOW: list[str] = ["team_report", "statistics_dashboard"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

_config_yaml = Path("config.yaml")
_yaml_config = {}
if _config_yaml.exists():
    with open(_config_yaml, "r", encoding="utf-8") as f:
        _yaml_config = yaml.safe_load(f) or {}


def get_yaml(key: str, default=None):
    keys = key.split(".")
    node = _yaml_config
    for k in keys:
        if isinstance(node, dict) and k in node:
            node = node[k]
        else:
            return default
    return node
