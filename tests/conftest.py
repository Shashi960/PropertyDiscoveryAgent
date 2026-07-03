import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


@pytest.fixture(autouse=True)
def reset_data_cache():
    from property_agent.data.loader import clear_cache
    from property_agent.data.session_store import clear_sessions

    clear_cache()
    clear_sessions()
    yield
    clear_cache()
    clear_sessions()
