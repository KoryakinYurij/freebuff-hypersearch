"""RunManager: research run isolation — vault/runs/<date>_<slug>/ + manifest."""

import json
import re
from datetime import UTC, datetime
from pathlib import Path

from hypersearch.vault.store import _vault_root


def _slugify(topic: str) -> str:
    """Turn a topic string into a filesystem-safe slug."""
    slug = topic.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")[:80]


class RunManager:
    """Manage isolated research run directories and manifests."""

    def __init__(self) -> None:
        self.root = _vault_root()
        self.runs_dir = self.root / "runs"

    @property
    def _current_run_link(self) -> Path:
        return self.runs_dir / "_current"

    def init_run(self, topic: str) -> dict:
        """Create a new run directory with manifest. Returns run metadata."""
        slug = _slugify(topic)
        date = datetime.now(UTC).strftime("%Y-%m-%d")
        run_id = f"{date}_{slug}"
        run_dir = self.runs_dir / run_id

        if run_dir.exists():
            return {
                "run_id": run_id,
                "run_dir": str(run_dir.relative_to(self.root.parent)),
                "status": "exists",
                "error": "Run directory already exists. Use a different topic or remove the existing run.",
            }

        run_dir.mkdir(parents=True, exist_ok=False)

        now = datetime.now(UTC).isoformat()
        manifest = {
            "run_id": run_id,
            "topic": topic,
            "slug": slug,
            "created_at": now,
            "phase": "init",
            "source_ids": [],
            "tool_calls": 0,
            "errors": [],
            "profile": "full",
        }
        manifest_path = run_dir / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        # Create empty artifact placeholders
        (run_dir / "query.md").write_text("", encoding="utf-8")
        (run_dir / "plan.md").write_text("", encoding="utf-8")

        # Symlink _current → run_dir
        if self._current_run_link.exists() or self._current_run_link.is_symlink():
            self._current_run_link.unlink()
        self._current_run_link.symlink_to(run_dir.name, target_is_directory=True)

        return {
            "run_id": run_id,
            "run_dir": str(run_dir.relative_to(self.root.parent)),
            "status": "created",
        }

    def status(self) -> dict:
        """Return the current run manifest, or empty if no run active."""
        link = self._current_run_link
        if not link.is_symlink():
            return {"active_run": None, "message": "No active run. Run 'hypersearch run init <topic>' first."}

        # Broken symlink: is_symlink() is True but the target is gone
        # (Path.exists() follows the link and returns False for dangling ones).
        if not link.exists():
            return {"active_run": None, "message": "Current run symlink is broken — target does not exist."}

        try:
            resolved = link.resolve()
        except (FileNotFoundError, RuntimeError):
            return {"active_run": None, "message": "Current run symlink is broken — target does not exist."}

        manifest_path = resolved / "manifest.json"
        if not manifest_path.exists():
            return {"active_run": str(resolved.name), "message": "Manifest missing — run directory may be corrupted."}

        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {"active_run": str(resolved.name), "message": "Manifest corrupted — cannot parse JSON."}

        # Count artifacts present
        artifacts = {}
        for name in ["query.md", "plan.md", "draft.md", "critique.md", "contradictions.md", "final_report.md"]:
            f = resolved / name
            if f.exists():
                artifacts[name] = f.stat().st_size
        manifest["_artifacts"] = artifacts
        return manifest

    def close(self) -> None:
        pass
