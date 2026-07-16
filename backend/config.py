"""Central config — loaded once via get_settings()."""

import functools
import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    SHOT_COUNT: int = int(os.getenv("SHOT_COUNT", "8192"))
    USE_SIMULATOR: bool = os.getenv("USE_SIMULATOR", "false").lower() == "true"
    IBM_QUANTUM_TOKEN: str = os.getenv("IBM_QUANTUM_TOKEN", "")
    IBM_QUANTUM_BACKEND: str = os.getenv("IBM_QUANTUM_BACKEND", "ibm_brisbane")
    FRONTEND_ORIGIN: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")


@functools.lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
