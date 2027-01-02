import os

CLOUD_MODE = os.getenv("CLOUD_MODE", "false").lower() == "true"


def is_cloud_mode() -> bool:
    return CLOUD_MODE