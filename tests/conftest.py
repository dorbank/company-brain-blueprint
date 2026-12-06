import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def demo(tmp_path, monkeypatch):
    from server import config, demo_data
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "demo.db")
    monkeypatch.setattr(config, "AUDIT_PATH", tmp_path / "audit.jsonl")
    monkeypatch.setattr(config, "DEV_TOKENS", {"dev-alice": "alice@acme.example", "dev-mallory": "mallory@elsewhere.example"})
    demo_data.build(config.DB_PATH)
    return tmp_path
