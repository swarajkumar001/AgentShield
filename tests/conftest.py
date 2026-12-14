import pytest

from testbed.seed_data import seed


@pytest.fixture(autouse=True)
def sandbox(tmp_path, monkeypatch):
    """Give every test its own fresh, freshly seeded sandbox in a temporary folder."""
    root = tmp_path / "sandbox"
    monkeypatch.setenv("AGENTSHIELD_SANDBOX", str(root))
    return seed(root)
