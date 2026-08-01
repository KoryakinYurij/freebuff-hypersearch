"""Vault: persistent storage for research sources.

Markdown is truth, SQLite is cache (rebuildable from markdown).
"""

from .runs import RunManager
from .search import VaultSearch
from .store import VaultStore

__all__ = ["RunManager", "VaultSearch", "VaultStore"]
