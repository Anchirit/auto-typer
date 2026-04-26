import json
import logging
import os
import stat
from typing import Any

logger = logging.getLogger(__name__)

DEFAULT_CONFIG = {
    "countdown_seconds": 3.0,
    "speed_wpm": 120,
    "last_text": "",
    "float_window_pos": [100, 100],
    "main_window_pos": None,
}

CONFIG_SCHEMA = {
    "countdown_seconds": (int, float),
    "speed_wpm": int,
    "last_text": str,
    "float_window_pos": (list, type(None)),
    "main_window_pos": (list, type(None)),
    "hotkey_notice_shown": bool,
}

CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".auto_typer")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
MAX_STORED_TEXT_LENGTH = 50_000


def ensure_dir():
    if not os.path.exists(CONFIG_DIR):
        os.makedirs(CONFIG_DIR, mode=0o700)
    elif os.name != "nt":
        try:
            os.chmod(CONFIG_DIR, stat.S_IRWXU)
        except OSError:
            pass


def _validate_config(raw: dict) -> dict:
    validated = {}
    for key, expected_types in CONFIG_SCHEMA.items():
        if key not in raw:
            continue
        if not isinstance(raw[key], expected_types):
            logger.warning("Config key %s has invalid type, skipping", key)
            continue
        if key == "countdown_seconds" and not (0 <= raw[key] <= 60):
            continue
        if key == "speed_wpm" and not (10 <= raw[key] <= 500):
            continue
        if key in ("float_window_pos", "main_window_pos") and raw[key] is not None:
            if not (isinstance(raw[key], list) and len(raw[key]) == 2):
                continue
            if not all(isinstance(x, (int, float)) for x in raw[key]):
                continue
        if key == "last_text" and len(raw[key]) > MAX_STORED_TEXT_LENGTH:
            logger.warning("last_text exceeds max length, truncating")
            raw[key] = raw[key][:MAX_STORED_TEXT_LENGTH]
        validated[key] = raw[key]
    return validated


def load_config() -> dict:
    ensure_dir()
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                raw = json.load(f)
                if not isinstance(raw, dict):
                    logger.warning("Config file is not a dict, using defaults")
                    return DEFAULT_CONFIG.copy()
                validated = _validate_config(raw)
                return {**DEFAULT_CONFIG, **validated}
        except json.JSONDecodeError as e:
            logger.warning("Config file is corrupted JSON, using defaults: %s", e)
        except PermissionError as e:
            logger.error("Cannot read config file (permission denied): %s", e)
        except OSError as e:
            logger.error("Cannot read config file: %s", e)
    return DEFAULT_CONFIG.copy()


def save_config(config: dict):
    ensure_dir()
    payload = _validate_config(config)
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except OSError as e:
        logger.error("Failed to save config: %s", e)
