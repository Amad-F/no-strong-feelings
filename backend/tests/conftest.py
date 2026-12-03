import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Tests always use the deterministic offline pipeline: no API keys, no network, no artificial delay.
os.environ["DEMO_OFFLINE"] = "true"
os.environ["OFFLINE_STEP_DELAY"] = "0"
for key in ("SERPAPI_API_KEY", "ADZUNA_APP_ID", "ADZUNA_APP_KEY", "TAVILY_API_KEY"):
    os.environ.pop(key, None)


@pytest.fixture
def anyio_backend():
    return "asyncio"
