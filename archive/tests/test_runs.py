"""Tests for RunManager — run init / status."""

import json
import shutil
import sys

import pytest

from hypersearch.vault.runs import RunManager, _slugify


class TestSlugify:
    def test_basic(self):
        assert _slugify("Hello World") == "hello-world"

    def test_special_chars(self):
        assert _slugify("AI & ML: What's Next?") == "ai-ml-whats-next"

    def test_multiple_spaces(self):
        assert _slugify("  many   spaces  ") == "many-spaces"

    def test_russian(self):
        result = _slugify("квантовая запутанность")
        assert len(result) > 0
        assert " " not in result

    def test_truncation(self):
        long_topic = "a" * 200
        result = _slugify(long_topic)
        assert len(result) <= 80


class TestRunInit:
    def test_creates_run_directory(self, tmp_vault, monkeypatch):
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        result = rm.init_run("Test Topic")
        rm.close()

        assert result["status"] == "created"
        run_dir = tmp_vault / "runs" / result["run_id"]
        assert run_dir.is_dir()

        manifest = json.loads((run_dir / "manifest.json").read_text())
        assert manifest["topic"] == "Test Topic"
        assert manifest["phase"] == "init"
        assert manifest["source_ids"] == []

        assert (run_dir / "query.md").exists()
        assert (run_dir / "plan.md").exists()

    def test_current_symlink(self, tmp_vault, monkeypatch):
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        result = rm.init_run("Current Run")
        rm.close()

        link = tmp_vault / "runs" / "_current"
        assert link.is_symlink()
        assert link.resolve().name == result["run_id"]

    def test_duplicate_init_returns_exists(self, tmp_vault, monkeypatch):
        """Second init with the same slug reports status 'exists' (T8)."""
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        rm.init_run("Dup Topic")
        result = rm.init_run("Dup Topic")
        rm.close()
        assert result["status"] == "exists"


class TestRunStatus:
    def test_no_active_run(self, tmp_vault, monkeypatch):
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        status = rm.status()
        rm.close()
        assert status["active_run"] is None

    def test_status_after_init(self, tmp_vault, monkeypatch):
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        rm.init_run("Status Test")

        status = rm.status()
        assert status["run_id"].endswith("status-test")
        assert status["topic"] == "Status Test"
        rm.close()

    def test_status_broken_symlink(self, tmp_vault, monkeypatch):
        """status() classifies a dangling _current symlink instead of crashing (T8)."""
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        result = rm.init_run("Doomed Run")
        run_dir = tmp_vault / "runs" / result["run_id"]
        shutil.rmtree(run_dir)  # break the _current symlink target

        status = rm.status()
        assert status["active_run"] is None
        assert "broken" in status["message"].lower()
        rm.close()

    def test_status_corrupted_manifest(self, tmp_vault, monkeypatch):
        """status() reports corrupted manifest JSON without a traceback (T8)."""
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        result = rm.init_run("Corrupt Run")
        run_dir = tmp_vault / "runs" / result["run_id"]
        (run_dir / "manifest.json").write_text("{not json", encoding="utf-8")

        status = rm.status()
        assert status["active_run"] == result["run_id"]
        assert "corrupt" in status["message"].lower()
        rm.close()

    def test_status_missing_manifest(self, tmp_vault, monkeypatch):
        """status() reports missing manifest without a traceback (T8)."""
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        result = rm.init_run("Bare Run")
        run_dir = tmp_vault / "runs" / result["run_id"]
        (run_dir / "manifest.json").unlink()

        status = rm.status()
        assert status["active_run"] == result["run_id"]
        assert "manifest" in status["message"].lower()
        rm.close()


class TestRunTrack:
    """RunManager.track — phase / source_ids updates (T19)."""

    def _active_run(self, tmp_vault, monkeypatch, topic="Track Topic"):
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        rm.init_run(topic)
        return rm

    def test_updates_phase(self, tmp_vault, monkeypatch):
        rm = self._active_run(tmp_vault, monkeypatch)
        result = rm.track(phase="sweep")
        assert result["phase"] == "sweep"

        # Persisted to disk
        status = rm.status()
        assert status["phase"] == "sweep"
        rm.close()

    def test_adds_source_ids(self, tmp_vault, monkeypatch):
        rm = self._active_run(tmp_vault, monkeypatch)
        result = rm.track(add_sources=["aaa111", "bbb222"])
        assert result["source_ids"] == ["aaa111", "bbb222"]
        rm.close()

    def test_deduplicates_source_ids(self, tmp_vault, monkeypatch):
        rm = self._active_run(tmp_vault, monkeypatch)
        rm.track(add_sources=["aaa111", "bbb222"])
        result = rm.track(add_sources=["aaa111", "ccc333"])
        assert result["source_ids"] == ["aaa111", "bbb222", "ccc333"]
        rm.close()

    def test_phase_and_sources_together(self, tmp_vault, monkeypatch):
        rm = self._active_run(tmp_vault, monkeypatch)
        result = rm.track(phase="analysis", add_sources=["aaa111"])
        assert result["phase"] == "analysis"
        assert result["source_ids"] == ["aaa111"]
        rm.close()

    def test_no_flags_raises(self, tmp_vault, monkeypatch):
        rm = self._active_run(tmp_vault, monkeypatch)
        with pytest.raises(ValueError, match="At least one of"):
            rm.track()
        rm.close()

    def test_unknown_phase_raises(self, tmp_vault, monkeypatch):
        rm = self._active_run(tmp_vault, monkeypatch)
        with pytest.raises(ValueError, match="Unknown phase"):
            rm.track(phase="bogus")
        rm.close()

    def test_no_active_run_raises(self, tmp_vault, monkeypatch):
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        with pytest.raises(ValueError, match="No active run"):
            rm.track(phase="sweep")
        rm.close()

    def test_broken_symlink_raises(self, tmp_vault, monkeypatch):
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        rm = RunManager()
        result = rm.init_run("Broken Track")
        shutil.rmtree(tmp_vault / "runs" / result["run_id"])  # break _current target
        with pytest.raises(ValueError, match="broken"):
            rm.track(phase="sweep")
        rm.close()


class TestCliRunContract:
    """CLI-level regression: duplicate init must exit non-zero (T8)."""

    def test_duplicate_init_exits_nonzero(self, tmp_vault, monkeypatch, capsys):
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)

        # First init: exit code 0
        monkeypatch.setattr(sys, "argv", ["hypersearch", "run", "init", "Dup Topic"])
        from hypersearch import cli

        cli.main()
        assert "created" in capsys.readouterr().out

        # Second init with same slug: must be an error at CLI level
        with pytest.raises(SystemExit) as excinfo:
            cli.main()
        assert excinfo.value.code != 0
        assert "exists" in capsys.readouterr().out

    def test_run_status_no_active(self, tmp_vault, monkeypatch, capsys):
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        monkeypatch.setattr(sys, "argv", ["hypersearch", "run", "status"])
        from hypersearch import cli

        cli.main()
        out = capsys.readouterr().out
        assert "No active run" in out

    def test_track_updates_phase_and_sources(self, tmp_vault, monkeypatch, capsys):
        """run track persists phase + source ids end-to-end via CLI (T19)."""
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        from hypersearch import cli

        monkeypatch.setattr(sys, "argv", ["hypersearch", "run", "init", "Track CLI"])
        cli.main()

        monkeypatch.setattr(
            sys, "argv", ["hypersearch", "run", "track", "--phase", "sweep", "--add-source", "abc123"]
        )
        cli.main()
        out = capsys.readouterr().out
        assert '"phase": "sweep"' in out
        assert "abc123" in out

    def test_track_no_flags_exits_nonzero(self, tmp_vault, monkeypatch, capsys):
        """run track without flags must be an error at CLI level (T19)."""
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        from hypersearch import cli

        monkeypatch.setattr(sys, "argv", ["hypersearch", "run", "init", "Track No Flags"])
        cli.main()

        monkeypatch.setattr(sys, "argv", ["hypersearch", "run", "track"])
        with pytest.raises(SystemExit) as excinfo:
            cli.main()
        assert excinfo.value.code == 2

    def test_track_no_active_run_exits_nonzero(self, tmp_vault, monkeypatch, capsys):
        """run track without an active run must exit non-zero (T19)."""
        monkeypatch.setattr("hypersearch.vault.runs._vault_root", lambda: tmp_vault)
        from hypersearch import cli

        monkeypatch.setattr(sys, "argv", ["hypersearch", "run", "track", "--phase", "sweep"])
        with pytest.raises(SystemExit) as excinfo:
            cli.main()
        assert excinfo.value.code == 2
