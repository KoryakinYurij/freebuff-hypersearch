"""Shared fixtures for vault tests."""

import pytest

from hypersearch.vault import VaultSearch, VaultStore


@pytest.fixture
def tmp_vault(tmp_path, monkeypatch):
    """Isolated vault root in a temp directory."""
    vault_dir = tmp_path / "vault"
    vault_dir.mkdir()
    monkeypatch.setattr(
        "hypersearch.vault.store._vault_root",
        lambda: vault_dir,
    )
    return vault_dir


@pytest.fixture
def store(tmp_vault):
    """VaultStore with isolated in-memory DB and temp vault dir."""
    s = VaultStore(db_path=tmp_vault / "index.db")
    yield s
    s.close()


@pytest.fixture
def search(store):
    """VaultSearch wrapping an isolated store."""
    s = VaultSearch(store)
    yield s
    s.close()


@pytest.fixture
def note_id(store):
    """A pre-created note, returns its ID."""
    return store.add_note("Test Note", "This is test content.", url="https://example.com/test")
