"""Tests for _vault_root resolution logic."""

from pathlib import Path

from hypersearch.vault.store import _vault_root


def test_env_override_wins(tmp_path, monkeypatch):
    custom_path = tmp_path / "custom"
    monkeypatch.setenv("HYPERSEARCH_VAULT_DIR", str(custom_path))
    assert _vault_root() == custom_path


def test_env_override_expands_tilde(monkeypatch):
    monkeypatch.setenv("HYPERSEARCH_VAULT_DIR", "~/somevault")
    result = _vault_root()
    assert "~" not in str(result)
    assert result.is_absolute()


def test_walk_up_from_nested(tmp_path, monkeypatch):
    monkeypatch.delenv("HYPERSEARCH_VAULT_DIR", raising=False)
    proj = tmp_path / "proj"
    proj_vault = proj / "vault"
    proj_vault.mkdir(parents=True)
    (proj / "pyproject.toml").touch()

    nested = proj / "a" / "b"
    nested.mkdir(parents=True)
    monkeypatch.chdir(nested)

    assert _vault_root() == proj_vault


def test_fallback(tmp_path, monkeypatch):
    monkeypatch.delenv("HYPERSEARCH_VAULT_DIR", raising=False)
    monkeypatch.chdir(tmp_path)
    result = _vault_root()

    assert result.name == "vault"
    has_anchor_above = any(
        (lvl / "vault").is_dir() or (lvl / "pyproject.toml").exists()
        for lvl in [Path.cwd(), *Path.cwd().parents]
    )
    if not has_anchor_above:
        assert result == Path.cwd() / "vault"
